import os
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any


def _retry_delay(response: Any, attempt: int) -> float:
    value = response.headers.get("Retry-After", "")
    try:
        return max(0.0, float(value))
    except (TypeError, ValueError):
        try:
            retry_at = parsedate_to_datetime(value)
            return max(0.0, (retry_at - datetime.now(timezone.utc)).total_seconds())
        except (TypeError, ValueError, OverflowError):
            return float(2**attempt)


def _post_with_retries(requests: Any, url: str, body: dict[str, Any], headers: dict[str, str], timeout: float, want_json: bool):
    format_retried = False
    attempt = 0
    while True:
        try:
            response = requests.post(url, json=body, headers=headers, timeout=timeout)
        except requests.Timeout:
            if attempt >= 4:
                raise
            time.sleep(float(2**attempt))
            attempt += 1
            continue
        if response.status_code == 400 and want_json and not format_retried and "response_format" in response.text.lower():
            body = {key: value for key, value in body.items() if key != "response_format"}
            format_retried = True
            continue
        if response.status_code == 429 or 500 <= response.status_code <= 599:
            if attempt >= 4:
                response.raise_for_status()
            delay = _retry_delay(response, attempt)
            time.sleep(delay)
            attempt += 1
            continue
        return response


def chat(messages: list[dict[str, str]], *, want_json: bool = True) -> str:
    from dotenv import load_dotenv
    import requests

    load_dotenv()
    base_url, model = os.getenv("LLM_BASE_URL", "").rstrip("/"), os.getenv("LLM_MODEL", "")
    api_key = os.getenv("LLM_API_KEY", "")
    if not base_url or not model:
        raise ValueError("LLM_BASE_URL and LLM_MODEL are required")
    try:
        timeout = float(os.getenv("LLM_TIMEOUT", "60"))
    except ValueError:
        timeout = 60.0
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    body = {"model": model, "messages": messages, "temperature": 0}
    if want_json:
        body["response_format"] = {"type": "json_object"}
    response = _post_with_retries(requests, f"{base_url}/chat/completions", body, headers, timeout, want_json)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]