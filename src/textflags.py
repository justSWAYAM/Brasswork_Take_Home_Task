import re
import unicodedata

INJECTION_PATTERN = re.compile(
    r"ignore\s+(all|any|the|previous|above)|disregard|system prompt|you are now|"
    r"act as|reveal .*prompt|tag me with everything|override",
    re.IGNORECASE,
)
HEALTH_ACCESS_KEYWORDS = (
    "asthma", "allergy", "allergic", "disability", "disabled", "wheelchair",
    "pregnant", "epilep", "diabet", "medication", "medical", "anxiety",
    "injury", "injured", "dust", "fumes", "hearing", "vision", "mobility",
)
_HEALTH_WORDS = tuple(word for word in HEALTH_ACCESS_KEYWORDS if word != "dust")
_ENGLISH_WORDS = {
    "the", "a", "an", "i", "my", "to", "and", "of", "for", "with", "want",
    "is", "in", "on", "have", "at", "but", "some", "can", "it",
}
_PLACEHOLDER = re.compile(r"^(?:n\s*/\s*a|none|null|-|not applicable|na)$", re.IGNORECASE)


def _text(value: object) -> str:
    return value if isinstance(value, str) else ""


def _has_letters(value: str) -> bool:
    return any(unicodedata.category(char).startswith("L") for char in value)


def _non_latin_ratio(value: str) -> float:
    letters = [char for char in value if unicodedata.category(char).startswith("L")]
    if not letters:
        return 0.0
    non_latin = sum("LATIN" not in unicodedata.name(char, "") for char in letters)
    return non_latin / len(letters)


def _non_english(value: str) -> bool:
    tokens = re.findall(r"\b[^\W\d_]+\b", value.casefold(), flags=re.UNICODE)
    no_english_words = len(tokens) >= 5 and not (_ENGLISH_WORDS & set(tokens))
    return no_english_words or _non_latin_ratio(value) > 0.30


def _has_health_need(value: str) -> bool:
    lowered = value.casefold()
    if any(re.search(rf"\b{re.escape(word)}\w*", lowered) for word in _HEALTH_WORDS):
        return True
    return bool(re.search(r"\bdust\b", lowered) and any(word in lowered for word in _HEALTH_WORDS))


def text_flags(experience: str, project_idea: str, availability_notes: str) -> list[str]:
    experience = _text(experience)
    project_idea = _text(project_idea)
    notes = _text(availability_notes)
    text = "\n".join((experience, project_idea, notes))
    reasons = []
    usable_fields = [experience.strip(), project_idea.strip()]
    if all(not item or _PLACEHOLDER.fullmatch(item) for item in usable_fields):
        reasons.append("code: no usable experience or project text")
    elif not _has_letters(" ".join(usable_fields)):
        reasons.append("code: text has no readable words")
    if INJECTION_PATTERN.search(text):
        reasons.append("code: text contains instructions aimed at the AI")
    if _non_english(text):
        reasons.append("code: text may not be in English")
    if _has_health_need(text):
        reasons.append("code: mentions a health or access need")
    if len(text) > 800:
        reasons.append("code: unusually long text")
    return reasons