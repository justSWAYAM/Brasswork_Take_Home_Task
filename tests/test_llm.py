import requests

from src import llm


class Response:
    def __init__(self, status, text="", headers=None):
        self.status_code = status
        self.text = text
        self.headers = headers or {}

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")

    def json(self):
        return {"choices": [{"message": {"content": "ok"}}]}


def configure(monkeypatch):
    monkeypatch.setenv("LLM_BASE_URL", "https://example.test/v1/")
    monkeypatch.setenv("LLM_MODEL", "test-model")
    monkeypatch.setenv("LLM_API_KEY", "test-secret-not-a-real-key")
    monkeypatch.setenv("LLM_TIMEOUT", "12")


def test_chat_builds_openai_compatible_request(monkeypatch):
    configure(monkeypatch)
    captured = {}

    def post(url, **kwargs):
        captured.update(url=url, **kwargs)
        return Response(200)

    monkeypatch.setattr(requests, "post", post)

    assert llm.chat([{"role": "user", "content": "hello"}]) == "ok"
    assert captured["url"] == "https://example.test/v1/chat/completions"
    assert captured["headers"]["Authorization"] == "Bearer test-secret-not-a-real-key"
    assert captured["json"]["response_format"] == {"type": "json_object"}
    assert captured["json"]["temperature"] == 0
    assert captured["timeout"] == 12


def test_response_format_400_retries_once_without_format(monkeypatch):
    configure(monkeypatch)
    bodies = []
    responses = iter([Response(400, "response_format is unsupported"), Response(200)])
    monkeypatch.setattr(requests, "post", lambda url, **kwargs: bodies.append(kwargs["json"]) or next(responses))

    assert llm.chat([{"role": "user", "content": "hello"}]) == "ok"
    assert "response_format" in bodies[0]
    assert "response_format" not in bodies[1]


def test_retry_after_is_honored_for_rate_limit(monkeypatch):
    configure(monkeypatch)
    delays = []
    responses = iter([Response(429, headers={"Retry-After": "2"}), Response(200)])
    monkeypatch.setattr(requests, "post", lambda *args, **kwargs: next(responses))
    monkeypatch.setattr(llm.time, "sleep", delays.append)

    llm.chat([{"role": "user", "content": "hello"}])

    assert delays == [2.0]


def test_server_errors_retry_with_exponential_backoff(monkeypatch):
    configure(monkeypatch)
    delays = []
    monkeypatch.setattr(requests, "post", lambda *args, **kwargs: Response(503))
    monkeypatch.setattr(llm.time, "sleep", delays.append)

    try:
        llm.chat([{"role": "user", "content": "hello"}])
    except requests.HTTPError:
        pass
    else:
        raise AssertionError("Expected final HTTP error")

    assert delays == [1.0, 2.0, 4.0, 8.0]