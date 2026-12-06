import re
from typing import Any

from src.textflags import text_flags

ALLOWED_TAGS = {
    "woodworking", "electronics", "3d_printing", "laser_cutting", "textiles",
    "metalwork", "software", "repair",
}
TAG_PATTERNS = {
    "electronics": [r"\bsolder\w*", r"\barduino\b", r"\bcircuit\w*", r"\bled\b", r"\bsensors?\b", r"\braspberry\b", r"\bmicrocontrollers?\b", r"\bmultimeter\b", r"\besp32\b", r"\bbreadboard\b"],
    "3d_printing": [r"\b3d[ -]*print\w*", r"\bprinters?\b", r"\bfilament\b", r"\bpla\b", r"\bcad\b", r"\bresin\b"],
    "woodworking": [r"\bwood\w*", r"\bcarpent\w*", r"\bjoinery\b", r"\bsaw\w*", r"\blathe\b", r"\bfurniture\b", r"\bplywood\b", r"\bchisels?\b"],
    "metalwork": [r"\bweld\w*", r"\bmig\b", r"\btig\b", r"\bmetal\w*", r"\bforge\w*", r"\bsteel\b", r"\blathe-metal\b", r"\bbraz\w*"],
    "textiles": [r"\bsew\w*", r"\bknit\w*", r"\bquilt\w*", r"\bfabric\b", r"\bembroider\w*", r"\bcrochet\w*", r"\bloom\b", r"\btextile\w*"],
    "software": [r"\bpython\b", r"\bcode\w*", r"\bcoding\b", r"\bscripts?\b", r"\bprogram\w*", r"\bapps?\b", r"\bsoftware\b", r"\bjavascript\b", r"\bdashboard\b"],
    "repair": [r"\brepair\w*", r"\bfix\w*", r"\bbroken\b", r"\bmend\w*", r"\brestore\w*", r"\brefurbish\w*"],
    "laser_cutting": [r"\blaser\b"],
}
SUGGESTED_AREA = {
    "electronics": "ELEC", "3d_printing": "PRINT3D", "woodworking": "WOOD",
    "metalwork": "METAL", "textiles": "TEXT", "laser_cutting": "LASER",
}
COMPILED_PATTERNS = {
    tag: [re.compile(pattern, re.IGNORECASE) for pattern in patterns]
    for tag, patterns in TAG_PATTERNS.items()
}


def _area_map(config: dict[str, Any]) -> dict[str, dict[str, Any]]:
    areas = config.get("areas", [])
    return {
        area["area_id"]: area for area in areas
        if isinstance(area, dict) and isinstance(area.get("area_id"), str)
    } if isinstance(areas, list) else {}


def _first_match(text: str, tag: str) -> re.Match[str] | None:
    for pattern in COMPILED_PATTERNS[tag]:
        match = pattern.search(text)
        if match:
            return match
    return None


def _sentence(text: str, start: int, end: int) -> str:
    left = max(text.rfind(mark, 0, start) for mark in ".!?\n") + 1
    ends = [text.find(mark, end) for mark in ".!?\n" if text.find(mark, end) >= 0]
    right = min(ends) + 1 if ends else len(text)
    return text[left:right].strip()[:160]


def _suggestions(tags: list[str], matches: dict[str, re.Match[str] | None], requested: list[str], area_map: dict[str, dict[str, Any]]) -> list[dict[str, str]]:
    suggestions = []
    for tag in tags:
        area_id = SUGGESTED_AREA.get(tag)
        match = matches[tag]
        if area_id in requested and area_id in area_map:
            suggestions.append({"area_id": area_id, "reason": f'keyword "{match.group(0)}"'})
    return suggestions


def _evidence(experience: str, project_idea: str, tags: list[str], matches: dict[str, re.Match[str] | None]) -> list[dict[str, str]]:
    evidence = []
    for tag in tags:
        match = matches[tag]
        source = experience if match.start() < len(experience) else project_idea
        offset = 0 if source is experience else len(experience) + 1
        quote = _sentence(source, max(0, match.start() - offset), match.end() - offset)
        if len(quote) >= 3:
            field = "experience" if source is experience else "project_idea"
            evidence.append({"field": field, "quote": quote})
        if len(evidence) == 4:
            break
    return evidence


def _summary(experience: str, project_idea: str, areas: list[str]) -> str:
    text = experience or project_idea
    sentence = re.split(r"(?<=[.!?])\s+|\n", text.strip(), maxsplit=1)[0][:160]
    if not sentence:
        return "There is nothing in the experience or project text to summarize."
    area_phrase = ", ".join(areas) if areas else "the requested areas"
    return f"Applicant asks for {area_phrase}. Experience: {sentence}"


def offline_draft(
    experience: str,
    project_idea: str,
    availability_notes: str,
    requested_areas_cfg: dict[str, Any],
) -> dict[str, Any]:
    experience = experience if isinstance(experience, str) else ""
    project_idea = project_idea if isinstance(project_idea, str) else ""
    availability_notes = availability_notes if isinstance(availability_notes, str) else ""
    text = f"{experience}\n{project_idea}"
    matched = {tag: _first_match(text, tag) for tag in sorted(ALLOWED_TAGS)}
    tags = sorted(tag for tag, match in matched.items() if match)
    area_map = _area_map(requested_areas_cfg)
    requested = requested_areas_cfg.get("requested_areas", [])
    requested = requested if isinstance(requested, list) else []
    suggestions = _suggestions(tags, matched, requested, area_map)
    evidence = _evidence(experience, project_idea, tags, matched)
    flags = text_flags(experience, project_idea, availability_notes)
    areas = [area_map[item].get("name", item) for item in requested if item in area_map]
    summary = _summary(experience, project_idea, areas)
    first_text = experience or project_idea
    questions = ["Ask what experience they have; the form is empty"] if not first_text.strip() else []
    return {
        "tags": tags,
        "summary": summary,
        "suggested_areas": suggestions,
        "evidence": evidence,
        "questions_for_staff": questions[:3],
        "needs_review": bool(flags),
        "review_reasons": flags,
        "drafted_by": "offline",
        "model": "",
    }