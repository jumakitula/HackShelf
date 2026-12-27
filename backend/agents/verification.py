"""Agent 3: Verification Agent."""

from __future__ import annotations

import json
import re
from typing import Any

from agents.prompts import VERIFICATION_SYSTEM_PROMPT, get_groq_llm
from models import ExtractedProject, RawProjectData, TechnicalCaseStudy, VerificationResult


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


def verify_deterministic(
    raw: RawProjectData,
    extracted: ExtractedProject,
    study: TechnicalCaseStudy,
) -> VerificationResult:
    """Rule-based grounded verifier checking award, tech, attribution, and fabricated URLs."""
    combined_text = "\n".join(
        [s.content + "\n" + "\n".join(s.bullets) for s in study.sections]
    )
    combined_lower = combined_text.lower()
    source_lower = raw.raw_text.lower()

    unsupported: list[str] = []
    notes: list[str] = []

    award_verified = (
        raw.hackathon_name.lower() in combined_lower
        and str(raw.year) in combined_text
        and raw.award.lower().split(",")[0].strip() in combined_lower
    )
    if not award_verified:
        unsupported.append(
            f"Award or hackathon metadata mismatch: expected '{raw.award}' at '{raw.hackathon_name} ({raw.year})'."
        )

    source_attribution_verified = raw.original_url.lower() in combined_lower
    if not source_attribution_verified:
        unsupported.append(f"Missing required original source URL: {raw.original_url}")

    # Detect any URLs in generated content not present in source metadata
    allowed_urls = {
        u.lower().rstrip("/")
        for u in [raw.original_url, raw.github_url, raw.demo_url, raw.source.source_url]
        if u
    }
    found_urls = re.findall(r"https?://[^\s\)\],;\"'>]+", combined_text)
    for url in found_urls:
        norm = url.lower().rstrip("./")
        if norm not in allowed_urls and not any(norm.startswith(a) for a in allowed_urls):
            unsupported.append(f"Unverified external URL not found in source record: {url}")

    # Verify tech stack items are grounded in hints or raw source text
    allowed_tech_blob = source_lower + " " + " ".join(raw.technologies_hint).lower()
    tech_verified = True
    for tech in extracted.technologies:
        token = tech.lower().strip()
        if token and token not in allowed_tech_blob:
            tech_verified = False
            unsupported.append(f"Technology '{tech}' is not present in the source text or hints.")

    if len(study.sections) < 4:
        unsupported.append("Case study has fewer than 4 sections.")

    score = 100 - len(unsupported) * 20
    score = max(0, min(100, score))
    approved = (
        score >= 80
        and award_verified
        and tech_verified
        and source_attribution_verified
        and not unsupported
    )

    if approved:
        notes.append("Award, technology stack, and original source attribution verified against source record.")
        feedback = "Approved: all claims and links match the documented source record."
    else:
        feedback = "Fix the following verification issues: " + "; ".join(unsupported)

    return VerificationResult(
        approved=approved,
        score=score,
        unsupported_claims=unsupported,
        award_verified=award_verified,
        tech_verified=tech_verified,
        source_attribution_verified=source_attribution_verified,
        feedback=feedback,
        sanitized_notes=notes,
    )


def run_verification_agent(
    raw: RawProjectData,
    extracted: ExtractedProject,
    study: TechnicalCaseStudy,
    *,
    llm: Any | None = None,
    use_llm: bool = True,
) -> VerificationResult:
    """Run Agent 3 to audit the generated case study against raw source facts."""
    if not use_llm:
        return verify_deterministic(raw, extracted, study)

    model = llm if llm is not None else get_groq_llm(temperature=0.0)
    schema_hint = json.dumps(VerificationResult.model_json_schema(), indent=2)
    user_prompt = (
        f"Audit the technical case study and return JSON conforming to:\n{schema_hint}\n\n"
        f"<source_data>\n"
        f"Title: {raw.title}\n"
        f"Hackathon: {raw.hackathon_name}\n"
        f"Year: {raw.year}\n"
        f"Award: {raw.award}\n"
        f"Original URL: {raw.original_url}\n"
        f"GitHub URL: {raw.github_url or 'null'}\n"
        f"Demo URL: {raw.demo_url or 'null'}\n"
        f"Source Directory URL: {raw.source.source_url}\n"
        f"Technology Hints: {', '.join(raw.technologies_hint)}\n\n"
        f"Documented Text:\n{raw.raw_text}\n"
        f"</source_data>\n\n"
        f"Generated Case Study to Audit:\n{study.model_dump_json(indent=2)}"
    )

    response = model.invoke(
        [
            ("system", VERIFICATION_SYSTEM_PROMPT),
            ("human", user_prompt),
        ]
    )
    payload = _extract_json_block(str(response.content))
    result = VerificationResult.model_validate(payload)
    # Enforce hard approval gate
    if (
        result.score < 80
        or not result.award_verified
        or not result.tech_verified
        or not result.source_attribution_verified
        or result.unsupported_claims
    ):
        result.approved = False
    return result
