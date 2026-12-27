"""LangGraph three-agent workflow: Extraction -> Analysis -> Verification (max 1 revision)."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal, TypedDict

from langgraph.graph import END, StateGraph

from agents.analysis import run_analysis_agent
from agents.extraction import run_extraction_agent
from agents.verification import run_verification_agent
from database import make_project_id
from models import (
    ExtractedProject,
    ProjectRecord,
    RawProjectData,
    TechnicalCaseStudy,
    VerificationResult,
)


class WorkflowState(TypedDict, total=False):
    raw_project: RawProjectData
    extracted: ExtractedProject
    case_study: TechnicalCaseStudy
    verification: VerificationResult
    revision_count: int
    processing_mode: Literal["groq_llm", "deterministic_grounded"]
    featured: bool
    use_llm: bool
    llm: Any
    final_record: ProjectRecord


def _extract_node(state: WorkflowState) -> dict[str, Any]:
    extracted, mode = run_extraction_agent(
        state["raw_project"],
        llm=state.get("llm"),
        use_llm=state.get("use_llm", True),
    )
    return {
        "extracted": extracted,
        "processing_mode": mode,
        "revision_count": 0,
    }


def _analyze_node(state: WorkflowState) -> dict[str, Any]:
    verification = state.get("verification")
    feedback = verification.feedback if verification and not verification.approved else None
    revision_count = state.get("revision_count", 0)
    if feedback is not None:
        revision_count += 1

    case_study = run_analysis_agent(
        state["raw_project"],
        state["extracted"],
        feedback=feedback,
        llm=state.get("llm"),
        use_llm=state.get("use_llm", True),
    )
    return {
        "case_study": case_study,
        "revision_count": revision_count,
    }


def _verify_node(state: WorkflowState) -> dict[str, Any]:
    verification = run_verification_agent(
        state["raw_project"],
        state["extracted"],
        state["case_study"],
        llm=state.get("llm"),
        use_llm=state.get("use_llm", True),
    )
    return {"verification": verification}


def _finalize_node(state: WorkflowState) -> dict[str, Any]:
    raw = state["raw_project"]
    extracted = state["extracted"]
    study = state["case_study"]
    verification = state["verification"]

    approved = verification.approved
    status: Literal["approved", "flagged"] = "approved" if approved else "flagged"
    notes = verification.feedback
    if not approved and verification.unsupported_claims:
        notes = f"Flagged after {state.get('revision_count', 0)} revision(s): " + "; ".join(
            verification.unsupported_claims
        )

    record = ProjectRecord(
        id=make_project_id(extracted.title, extracted.year),
        title=extracted.title,
        hackathon_name=extracted.hackathon_name,
        year=extracted.year,
        award=extracted.award,
        award_tier=extracted.award_tier,
        category=study.category,
        subtitle=study.subtitle,
        short_description=extracted.short_description,
        technologies=extracted.technologies,
        reading_time_minutes=study.reading_time_minutes,
        # Do NOT publish generated sections if verification failed
        content_sections=study.sections if approved else [],
        original_url=extracted.original_url,
        github_url=extracted.github_url,
        demo_url=extracted.demo_url,
        source=raw.source,
        verification_status=status,
        verification_score=verification.score,
        verification_notes=notes,
        processing_mode=state.get("processing_mode", "groq_llm"),
        featured=state.get("featured", False),
        created_at=datetime.now(timezone.utc).isoformat(),
    )
    return {"final_record": record}


def _route_after_verification(state: WorkflowState) -> Literal["revise", "finalize"]:
    verification = state["verification"]
    revision_count = state.get("revision_count", 0)
    if verification.approved:
        return "finalize"
    # Strictly at most ONE revision attempt
    if revision_count < 1:
        return "revise"
    return "finalize"


def build_hackshelf_graph():
    """Build and compile the simple LangGraph multi-agent workflow."""
    graph = StateGraph(WorkflowState)
    graph.add_node("extract", _extract_node)
    graph.add_node("analyze", _analyze_node)
    graph.add_node("verify", _verify_node)
    graph.add_node("finalize", _finalize_node)

    graph.set_entry_point("extract")
    graph.add_edge("extract", "analyze")
    graph.add_edge("analyze", "verify")
    graph.add_conditional_edges(
        "verify",
        _route_after_verification,
        {
            "revise": "analyze",
            "finalize": "finalize",
        },
    )
    graph.add_edge("finalize", END)
    return graph.compile()


def process_project(
    raw: RawProjectData,
    *,
    use_llm: bool = True,
    llm: Any | None = None,
    featured: bool = False,
) -> ProjectRecord:
    """Execute the full three-agent workflow for a single winning project."""
    app = build_hackshelf_graph()
    result = app.invoke(
        {
            "raw_project": raw,
            "use_llm": use_llm,
            "llm": llm,
            "featured": featured,
        }
    )
    return result["final_record"]
