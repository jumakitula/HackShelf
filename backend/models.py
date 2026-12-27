"""Pydantic models for data ingestion, multi-agent processing, and REST API responses."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, Field, field_validator


VerificationStatus = Literal["approved", "flagged", "pending"]
AwardTier = Literal["grand_prize", "category_winner", "sponsor_award", "finalist"]


class SourceInfo(BaseModel):
    """Attribution metadata for where a winning project record was retrieved."""

    source_name: str = Field(..., description="Origin source identifier (e.g., devpost, github_curated, official_blog)")
    source_url: str = Field(..., description="Direct URL of the announcement, gallery, or directory")
    retrieved_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO-8601 UTC timestamp when the data was collected",
    )
    license_note: str | None = Field(
        default=None,
        description="Optional license or attribution note for the source",
    )
    is_demo_fixture: bool = Field(
        default=False,
        description="True only if synthetic fixture data is used instead of a real hackathon winner",
    )


class RawProjectData(BaseModel):
    """Unprocessed source record collected before the multi-agent pipeline."""

    raw_id: str
    title: str
    hackathon_name: str
    year: int
    award: str
    award_tier: AwardTier = "category_winner"
    raw_text: str
    technologies_hint: list[str] = Field(default_factory=list)
    original_url: str
    github_url: str | None = None
    demo_url: str | None = None
    source: SourceInfo


class ExtractedProject(BaseModel):
    """Agent 1 output: structured facts extracted strictly from source text."""

    title: str
    hackathon_name: str
    year: int
    award: str
    award_tier: AwardTier = "category_winner"
    short_description: str = Field(..., description="Concise 1-2 sentence factual project summary")
    problem: str | None = None
    solution: str | None = None
    key_features: list[str] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)
    implementation_details: list[str] = Field(default_factory=list)
    github_url: str | None = None
    demo_url: str | None = None
    original_url: str
    missing_fields: list[str] = Field(default_factory=list)


class CaseStudySection(BaseModel):
    """A single readable section inside a Kindle-style technical case study."""

    order: int
    slug: str
    title: str
    content: str = Field(..., description="Clear Markdown-lite prose focused on technical facts")
    bullets: list[str] = Field(default_factory=list)
    fact_label: Literal["documented", "observation", "mixed"] = "documented"


class TechnicalCaseStudy(BaseModel):
    """Agent 2 output: structured, developer-focused technical case study."""

    subtitle: str
    reading_time_minutes: int = Field(default=3, ge=1, le=20)
    category: str = "AI & ML"
    sections: list[CaseStudySection] = Field(default_factory=list)
    revision_notes: str | None = None


class VerificationResult(BaseModel):
    """Agent 3 output: factual audit against the original source material."""

    approved: bool
    score: int = Field(ge=0, le=100)
    unsupported_claims: list[str] = Field(default_factory=list)
    award_verified: bool = True
    tech_verified: bool = True
    source_attribution_verified: bool = True
    feedback: str = ""
    sanitized_notes: list[str] = Field(default_factory=list)


class ProjectRecord(BaseModel):
    """Full stored/API representation of a winning hackathon project."""

    id: str
    title: str
    hackathon_name: str
    year: int
    award: str
    award_tier: AwardTier = "category_winner"
    category: str = "AI & ML"
    subtitle: str = ""
    short_description: str
    technologies: list[str] = Field(default_factory=list)
    reading_time_minutes: int = 4
    content_sections: list[CaseStudySection] = Field(default_factory=list)
    original_url: str
    github_url: str | None = None
    demo_url: str | None = None
    source: SourceInfo
    verification_status: VerificationStatus = "pending"
    verification_score: int = 0
    verification_notes: str = ""
    processing_mode: Literal["groq_llm", "deterministic_grounded"] = "groq_llm"
    featured: bool = False
    created_at: str

    @field_validator("technologies", mode="before")
    @classmethod
    def _clean_tech(cls, v: object) -> list[str]:
        if isinstance(v, list):
            seen: set[str] = set()
            result: list[str] = []
            for item in v:
                s = str(item).strip()
                if s and s.lower() not in seen:
                    seen.add(s.lower())
                    result.append(s)
            return result
        return []


class ProjectSummary(BaseModel):
    """Compact representation returned in listing/grid endpoints."""

    id: str
    title: str
    hackathon_name: str
    year: int
    award: str
    award_tier: AwardTier
    category: str
    subtitle: str
    short_description: str
    technologies: list[str]
    reading_time_minutes: int
    section_count: int
    original_url: str
    github_url: str | None = None
    demo_url: str | None = None
    source: SourceInfo
    verification_status: VerificationStatus
    verification_score: int
    processing_mode: Literal["groq_llm", "deterministic_grounded"]
    featured: bool
    created_at: str


class ProjectsResponse(BaseModel):
    items: list[ProjectSummary]
    total: int
    available_years: list[int]
    available_awards: list[str]


class HackathonSummary(BaseModel):
    name: str
    project_count: int
    years: list[int]


class CategorySummary(BaseModel):
    name: str
    count: int
    kind: Literal["category", "technology"]
