"""Agent 1: Project Extraction Agent."""

from __future__ import annotations

import json
import re
from typing import Any

from models import ExtractedProject, RawProjectData
from agents.prompts import EXTRACTION_SYSTEM_PROMPT, get_groq_llm


def _extract_json_block(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    else:
        brace_match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if brace_match:
            cleaned = brace_match.group(0)
    return json.loads(cleaned)


def _extract_labeled_section(text: str, label: str) -> str | None:
    pattern = rf"(?:^|\n){re.escape(label)}:\s*(.+?)(?=\n[A-Z][A-Za-z /&-]+:|\Z)"
    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
    if not match:
        return None
    value = match.group(1).strip()
    return value if value else None


def _extract_bullet_list(text: str, label: str) -> list[str]:
    block = _extract_labeled_section(text, label)
    if not block:
        return []
    items: list[str] = []
    for line in block.splitlines():
        cleaned = line.strip().lstrip("-*•").strip()
        if cleaned:
            items.append(cleaned)
    return items


def extract_deterministic(raw: RawProjectData) -> ExtractedProject:
    """Strictly grounded fallback parser when no GROQ_API_KEY is available."""
    overview = _extract_labeled_section(raw.raw_text, "Overview")
    problem = _extract_labeled_section(raw.raw_text, "Problem")
    solution = _extract_labeled_section(raw.raw_text, "Solution")
    key_features = _extract_bullet_list(raw.raw_text, "Key Features")
    implementation = _extract_bullet_list(raw.raw_text, "Implementation Details")
    tech_list = _extract_bullet_list(raw.raw_text, "Technologies") or list(raw.technologies_hint)

    # Deduplicate technologies preserving order
    seen: set[str] = set()
    technologies: list[str] = []
    for t in list(tech_list) + list(raw.technologies_hint):
        name = t.strip()
        if name and name.lower() not in seen:
            seen.add(name.lower())
            technologies.append(name)

    short_description = overview or solution or raw.raw_text.strip().split("\n")[0]
    if len(short_description) > 220:
        short_description = short_description[:217].rsplit(" ", 1)[0] + "..."

    missing: list[str] = []
    if not problem:
        missing.append("problem")
    if not solution:
        missing.append("solution")
    if not raw.github_url:
        missing.append("github_url")
    if not raw.demo_url:
        missing.append("demo_url")
    if not implementation:
        missing.append("implementation_details")

    return ExtractedProject(
        title=raw.title,
        hackathon_name=raw.hackathon_name,
        year=raw.year,
        award=raw.award,
        award_tier=raw.award_tier,
        short_description=short_description,
        problem=problem,
        solution=solution,
        key_features=key_features,
        technologies=technologies,
        implementation_details=implementation,
        github_url=raw.github_url,
        demo_url=raw.demo_url,
        original_url=raw.original_url,
        missing_fields=missing,
    )


def run_extraction_agent(
    raw: RawProjectData,
    *,
    llm: Any | None = None,
    use_llm: bool = True,
) -> tuple[ExtractedProject, str]:
    """Run Agent 1 to extract structured project facts.

    Returns (ExtractedProject, processing_mode).
    """
    if not use_llm:
        return extract_deterministic(raw), "deterministic_grounded"

    model = llm if llm is not None else get_groq_llm(temperature=0.0)
    schema_hint = json.dumps(ExtractedProject.model_json_schema(), indent=2)
    user_prompt = (
        f"Extract structured JSON conforming to this Pydantic schema:\n{schema_hint}\n\n"
        f"<source_data>\n"
        f"Title: {raw.title}\n"
        f"Hackathon: {raw.hackathon_name}\n"
        f"Year: {raw.year}\n"
        f"Award: {raw.award}\n"
        f"Award Tier: {raw.award_tier}\n"
        f"Original URL: {raw.original_url}\n"
        f"GitHub URL: {raw.github_url or 'null'}\n"
        f"Demo URL: {raw.demo_url or 'null'}\n"
        f"Technology Hints: {', '.join(raw.technologies_hint)}\n\n"
        f"Documented Content:\n{raw.raw_text}\n"
        f"</source_data>"
    )

    response = model.invoke(
        [
            ("system", EXTRACTION_SYSTEM_PROMPT),
            ("human", user_prompt),
        ]
    )
    payload = _extract_json_block(str(response.content))
    # Preserve authoritative attribution URLs & award metadata
    payload["title"] = raw.title
    payload["hackathon_name"] = raw.hackathon_name
    payload["year"] = raw.year
    payload["award"] = raw.award
    payload["award_tier"] = raw.award_tier
    payload["original_url"] = raw.original_url
    if raw.github_url and not payload.get("github_url"):
        payload["github_url"] = raw.github_url
    if raw.demo_url and not payload.get("demo_url"):
        payload["demo_url"] = raw.demo_url

    return ExtractedProject.model_validate(payload), "groq_llm"
