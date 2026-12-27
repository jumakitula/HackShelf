"""Unit tests for the LangGraph three-agent workflow."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents.workflow import process_project
from models import RawProjectData, SourceInfo


def _sample_raw() -> RawProjectData:
    return RawProjectData(
        raw_id="test:demo-1",
        title="TestVision",
        hackathon_name="DemoHack",
        year=2025,
        award="1st Place",
        award_tier="grand_prize",
        original_url="https://devpost.com/software/testvision",
        github_url="https://github.com/example/testvision",
        demo_url=None,
        technologies_hint=["Python", "FastAPI", "PyTorch"],
        source=SourceInfo(
            source_name="test_source",
            source_url="https://devpost.com/software/testvision",
        ),
        raw_text="""Subtitle: Real-time vision inference prototype
Overview: TestVision runs lightweight vision classification via FastAPI and PyTorch.
Problem: Developers need low-latency camera classification prototypes.
Solution: TestVision wraps PyTorch inference inside a typed FastAPI service.
Implementation Details:
- Serves image classification over Python and FastAPI.
- Executes model inference with PyTorch.
Key Features:
- Typed REST endpoint
- Fast local inference
Technologies:
- Python
- FastAPI
- PyTorch""",
    )


class _SequenceLLM:
    """Fake chat model returning scripted responses across Extraction, Analysis, and Verification."""

    def __init__(self, responses: list[dict[str, object]]) -> None:
        self._responses = responses
        self.calls = 0

    def invoke(self, _messages: object) -> SimpleNamespace:
        payload = self._responses[self.calls]
        self.calls += 1
        return SimpleNamespace(content=json.dumps(payload))


def test_deterministic_workflow_approves_grounded_project() -> None:
    record = process_project(_sample_raw(), use_llm=False, featured=True)
    assert record.verification_status == "approved"
    assert record.verification_score >= 80
    assert record.featured is True
    assert len(record.content_sections) >= 6
    assert record.processing_mode == "deterministic_grounded"


def test_llm_workflow_revises_once_then_approves() -> None:
    extracted = {
        "title": "TestVision",
        "hackathon_name": "DemoHack",
        "year": 2025,
        "award": "1st Place",
        "award_tier": "grand_prize",
        "short_description": "Vision inference via FastAPI and PyTorch.",
        "problem": "Need low-latency classification.",
        "solution": "Wraps PyTorch in FastAPI.",
        "key_features": ["Typed REST endpoint"],
        "technologies": ["Python", "FastAPI", "PyTorch"],
        "implementation_details": ["Uses PyTorch inside FastAPI"],
        "github_url": "https://github.com/example/testvision",
        "demo_url": None,
        "original_url": "https://devpost.com/software/testvision",
        "missing_fields": ["demo_url"],
    }
    bad_study = {
        "subtitle": "Draft study",
        "reading_time_minutes": 3,
        "category": "AI & ML",
        "sections": [
            {"order": 1, "slug": "overview", "title": "Project Overview", "content": "TestVision handles 1M RPS.", "bullets": [], "fact_label": "documented"}
        ],
    }
    reject = {
        "approved": False,
        "score": 40,
        "unsupported_claims": ["Claim '1M RPS' is unsupported."],
        "award_verified": True,
        "tech_verified": True,
        "source_attribution_verified": False,
        "feedback": "Remove '1M RPS' claim and include source URL.",
        "sanitized_notes": [],
    }
    revised_study = {
        "subtitle": "Grounded vision study",
        "reading_time_minutes": 3,
        "category": "AI & ML",
        "sections": [
            {"order": 1, "slug": "overview", "title": "Project Overview", "content": "TestVision runs PyTorch inside FastAPI.", "bullets": [], "fact_label": "documented"},
            {"order": 2, "slug": "sources", "title": "Source Links", "content": "https://devpost.com/software/testvision", "bullets": [], "fact_label": "documented"},
        ],
    }
    approve = {
        "approved": True,
        "score": 95,
        "unsupported_claims": [],
        "award_verified": True,
        "tech_verified": True,
        "source_attribution_verified": True,
        "feedback": "Verified.",
        "sanitized_notes": ["Clean"],
    }

    fake = _SequenceLLM([extracted, bad_study, reject, revised_study, approve])
    record = process_project(_sample_raw(), use_llm=True, llm=fake)
    assert fake.calls == 5  # extract + analyze + verify + revise + verify
    assert record.verification_status == "approved"
    assert record.verification_score == 95
    assert len(record.content_sections) == 2


def test_llm_workflow_flags_after_single_failed_revision() -> None:
    extracted = {
        "title": "TestVision",
        "hackathon_name": "DemoHack",
        "year": 2025,
        "award": "1st Place",
        "award_tier": "grand_prize",
        "short_description": "Vision inference via FastAPI and PyTorch.",
        "problem": None,
        "solution": None,
        "key_features": [],
        "technologies": ["Python", "FastAPI", "PyTorch"],
        "implementation_details": [],
        "github_url": None,
        "demo_url": None,
        "original_url": "https://devpost.com/software/testvision",
        "missing_fields": [],
    }
    bad_study = {
        "subtitle": "Bad draft",
        "reading_time_minutes": 2,
        "category": "AI & ML",
        "sections": [
            {"order": 1, "slug": "overview", "title": "Project Overview", "content": "Uses imaginary quantum chip.", "bullets": [], "fact_label": "documented"}
        ],
    }
    reject = {
        "approved": False,
        "score": 30,
        "unsupported_claims": ["Imaginary quantum chip is unsupported."],
        "award_verified": False,
        "tech_verified": False,
        "source_attribution_verified": False,
        "feedback": "Remove fabricated hardware.",
        "sanitized_notes": [],
    }

    fake = _SequenceLLM([extracted, bad_study, reject, bad_study, reject])
    record = process_project(_sample_raw(), use_llm=True, llm=fake)
    assert fake.calls == 5  # strictly capped at 1 revision
    assert record.verification_status == "flagged"
    assert record.content_sections == []  # generated content NOT published
