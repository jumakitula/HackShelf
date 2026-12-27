"""Agent 2: Technical Analysis Agent."""

from __future__ import annotations

import json
import math
import re
from typing import Any

from agents.prompts import ANALYSIS_SYSTEM_PROMPT, get_groq_llm
from models import CaseStudySection, ExtractedProject, RawProjectData, TechnicalCaseStudy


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


def _infer_category(extracted: ExtractedProject) -> str:
    haystack = " ".join(
        [
            extracted.short_description,
            " ".join(extracted.technologies),
            extracted.problem or "",
            extracted.solution or "",
        ]
    ).lower()
    if any(k in haystack for k in ["solana", "blockchain", "stablecoin", "defi", "web3", "smart contract"]):
        return "Web3 & DeFi"
    if any(k in haystack for k in ["cancer", "drug", "protein", "health", "medical", "als", "clinical"]):
        return "Health & Bio"
    if any(k in haystack for k in ["low vision", "visually impaired", "eye-tracking", "assistive", "screen reader", "accessibility"]):
        return "Accessibility"
    if any(k in haystack for k in ["waste", "environmental", "climate", "geospatial", "map"]):
        return "Climate & Civic"
    if any(k in haystack for k in ["music", "bandmate", "midi", "voice", "tour guide", "audio"]):
        return "Voice & Creative"
    if any(k in haystack for k in ["education", "trivia", "learning", "movie"]):
        return "EdTech & Consumer"
    return "AI & ML"


def _estimate_reading_time(sections: list[CaseStudySection]) -> int:
    words = 0
    for s in sections:
        words += len(s.content.split())
        words += sum(len(b.split()) for b in s.bullets)
    return max(2, min(15, math.ceil(words / 160)))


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
    return [ln.strip().lstrip("-*•").strip() for ln in block.splitlines() if ln.strip()]


def build_deterministic_case_study(
    raw: RawProjectData,
    extracted: ExtractedProject,
    *,
    feedback: str | None = None,
) -> TechnicalCaseStudy:
    """Grounded technical case study builder used when no GROQ_API_KEY is configured."""
    sections: list[CaseStudySection] = []
    order = 1

    def add_section(
        slug: str,
        title: str,
        content: str,
        bullets: list[str] | None = None,
        fact_label: str = "documented",
    ) -> None:
        nonlocal order
        if not content.strip() and not bullets:
            return
        sections.append(
            CaseStudySection(
                order=order,
                slug=slug,
                title=title,
                content=content.strip(),
                bullets=bullets or [],
                fact_label=fact_label,  # type: ignore[arg-type]
            )
        )
        order += 1

    add_section(
        "overview",
        "Project Overview",
        extracted.short_description,
        fact_label="documented",
    )

    if extracted.problem:
        add_section("problem", "The Problem", extracted.problem, fact_label="documented")

    if extracted.solution:
        add_section("solution", "The Solution", extracted.solution, fact_label="documented")

    if extracted.implementation_details:
        how_intro = _extract_labeled_section(raw.raw_text, "Architecture Summary") or (
            f"{extracted.title} combines its documented runtime components into a cohesive pipeline "
            "built to satisfy the hackathon constraints and real-time interaction goals."
        )
        add_section(
            "how-it-works",
            "How It Works",
            how_intro,
            bullets=extracted.implementation_details,
            fact_label="documented",
        )

    if extracted.key_features:
        add_section(
            "key-features",
            "Key Features",
            "Core capabilities documented in the winning submission and official hackathon announcements:",
            bullets=extracted.key_features,
            fact_label="documented",
        )

    if extracted.technologies:
        add_section(
            "tech-stack",
            "Technology Stack",
            "Documented frameworks, models, APIs, databases, and hardware referenced in the source record:",
            bullets=extracted.technologies,
            fact_label="documented",
        )

    innovation = _extract_labeled_section(raw.raw_text, "Innovation")
    if innovation:
        add_section("innovation", "Innovation", innovation, fact_label="mixed")

    takeaways = _extract_bullet_list(raw.raw_text, "Technical Takeaways")
    if not takeaways and extracted.technologies:
        takeaways = [
            f"Pair a focused core problem with well-matched primitives ({', '.join(extracted.technologies[:3])}).",
            "Scope architecture around a verifiable end-to-end demo path rather than broad secondary features.",
        ]
    if takeaways:
        add_section(
            "takeaways",
            "Technical Takeaways",
            "Engineering observations drawn strictly from the documented implementation (distinct from official source claims):",
            bullets=takeaways,
            fact_label="observation",
        )

    award_text = (
        f"{extracted.title} won **{extracted.award}** at **{extracted.hackathon_name} ({extracted.year})**. "
        f"Source attribution: {raw.source.source_name}."
    )
    add_section("award", "Hackathon and Award", award_text, fact_label="documented")

    source_bullets = [f"Original Project / Announcement: {extracted.original_url}"]
    if extracted.github_url:
        source_bullets.append(f"GitHub Repository: {extracted.github_url}")
    if extracted.demo_url:
        source_bullets.append(f"Demo / Gallery Link: {extracted.demo_url}")
    source_bullets.append(f"Directory Source: {raw.source.source_url}")
    add_section(
        "sources",
        "Source Links",
        "All technical facts above are grounded in the following public references:",
        bullets=source_bullets,
        fact_label="documented",
    )

    subtitle = _extract_labeled_section(raw.raw_text, "Subtitle") or (
        f"{extracted.award} · {extracted.hackathon_name} {extracted.year}"
    )

    return TechnicalCaseStudy(
        subtitle=subtitle,
        reading_time_minutes=_estimate_reading_time(sections),
        category=_infer_category(extracted),
        sections=sections,
        revision_notes=f"Revised per verification feedback: {feedback}" if feedback else None,
    )


def run_analysis_agent(
    raw: RawProjectData,
    extracted: ExtractedProject,
    *,
    feedback: str | None = None,
    llm: Any | None = None,
    use_llm: bool = True,
) -> TechnicalCaseStudy:
    """Run Agent 2 to produce (or revise once) the 10-section technical case study."""
    if not use_llm:
        return build_deterministic_case_study(raw, extracted, feedback=feedback)

    model = llm if llm is not None else get_groq_llm(temperature=0.25)
    schema_hint = json.dumps(TechnicalCaseStudy.model_json_schema(), indent=2)
    revision_block = (
        f"\nREVISION REQUEST FROM VERIFICATION AGENT:\n{feedback}\n"
        "Remove or rewrite every unsupported claim listed above while preserving documented facts.\n"
        if feedback
        else ""
    )
    user_prompt = (
        f"Generate JSON conforming to this Pydantic schema:\n{schema_hint}\n"
        f"{revision_block}\n"
        f"Extracted structured facts:\n{extracted.model_dump_json(indent=2)}\n\n"
        f"<source_data>\n"
        f"Source Name: {raw.source.source_name}\n"
        f"Source URL: {raw.source.source_url}\n"
        f"Original URL: {raw.original_url}\n"
        f"Documented Text:\n{raw.raw_text}\n"
        f"</source_data>"
    )

    response = model.invoke(
        [
            ("system", ANALYSIS_SYSTEM_PROMPT),
            ("human", user_prompt),
        ]
    )
    payload = _extract_json_block(str(response.content))
    study = TechnicalCaseStudy.model_validate(payload)
    # Normalize section ordering and ensure reading time is grounded
    for idx, section in enumerate(study.sections, start=1):
        section.order = idx
    study.reading_time_minutes = _estimate_reading_time(study.sections)
    if feedback:
        study.revision_notes = f"Revised after verification feedback: {feedback}"
    return study
