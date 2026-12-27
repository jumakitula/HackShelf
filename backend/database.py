"""SQLite persistence layer with deduplication and simple query filtering."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from config import DATABASE_PATH
from models import (
    CaseStudySection,
    CategorySummary,
    HackathonSummary,
    ProjectRecord,
    ProjectSummary,
    SourceInfo,
)

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS projects (
    id TEXT PRIMARY KEY,
    dedupe_key TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    hackathon_name TEXT NOT NULL,
    year INTEGER NOT NULL,
    award TEXT NOT NULL,
    award_tier TEXT NOT NULL DEFAULT 'category_winner',
    category TEXT NOT NULL DEFAULT 'AI & ML',
    subtitle TEXT NOT NULL DEFAULT '',
    short_description TEXT NOT NULL,
    technologies_json TEXT NOT NULL DEFAULT '[]',
    reading_time_minutes INTEGER NOT NULL DEFAULT 3,
    content_sections_json TEXT NOT NULL DEFAULT '[]',
    original_url TEXT NOT NULL,
    github_url TEXT,
    demo_url TEXT,
    source_json TEXT NOT NULL,
    verification_status TEXT NOT NULL DEFAULT 'pending',
    verification_score INTEGER NOT NULL DEFAULT 0,
    verification_notes TEXT NOT NULL DEFAULT '',
    processing_mode TEXT NOT NULL DEFAULT 'groq_llm',
    featured INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_projects_year ON projects(year);
CREATE INDEX IF NOT EXISTS idx_projects_hackathon ON projects(hackathon_name);
CREATE INDEX IF NOT EXISTS idx_projects_status ON projects(verification_status);
"""


def make_dedupe_key(title: str, hackathon_name: str, year: int) -> str:
    raw = f"{title.strip().lower()}|{hackathon_name.strip().lower()}|{int(year)}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


def make_project_id(title: str, year: int) -> str:
    slug_chars = [c.lower() if c.isalnum() else "-" for c in title.strip()]
    slug = "".join(slug_chars)
    while "--" in slug:
        slug = slug.replace("--", "-")
    slug = slug.strip("-")[:48] or "project"
    return f"{slug}-{year}"


@contextmanager
def get_connection(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    path = Path(db_path) if db_path is not None else DATABASE_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), timeout=10.0)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(db_path: Path | None = None) -> None:
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_SQL)


def _row_to_record(row: sqlite3.Row) -> ProjectRecord:
    sections_raw = json.loads(row["content_sections_json"] or "[]")
    source_raw = json.loads(row["source_json"] or "{}")
    technologies = json.loads(row["technologies_json"] or "[]")
    return ProjectRecord(
        id=row["id"],
        title=row["title"],
        hackathon_name=row["hackathon_name"],
        year=row["year"],
        award=row["award"],
        award_tier=row["award_tier"],
        category=row["category"],
        subtitle=row["subtitle"],
        short_description=row["short_description"],
        technologies=technologies,
        reading_time_minutes=row["reading_time_minutes"],
        content_sections=[CaseStudySection.model_validate(s) for s in sections_raw],
        original_url=row["original_url"],
        github_url=row["github_url"],
        demo_url=row["demo_url"],
        source=SourceInfo.model_validate(source_raw),
        verification_status=row["verification_status"],
        verification_score=row["verification_score"],
        verification_notes=row["verification_notes"],
        processing_mode=row["processing_mode"],
        featured=bool(row["featured"]),
        created_at=row["created_at"],
    )


def _record_to_summary(record: ProjectRecord) -> ProjectSummary:
    return ProjectSummary(
        id=record.id,
        title=record.title,
        hackathon_name=record.hackathon_name,
        year=record.year,
        award=record.award,
        award_tier=record.award_tier,
        category=record.category,
        subtitle=record.subtitle,
        short_description=record.short_description,
        technologies=record.technologies,
        reading_time_minutes=record.reading_time_minutes,
        section_count=len(record.content_sections),
        original_url=record.original_url,
        github_url=record.github_url,
        demo_url=record.demo_url,
        source=record.source,
        verification_status=record.verification_status,
        verification_score=record.verification_score,
        processing_mode=record.processing_mode,
        featured=record.featured,
        created_at=record.created_at,
    )


def upsert_project(record: ProjectRecord, db_path: Path | None = None) -> tuple[str, bool]:
    """Insert or update a project preventing duplicates by (title, hackathon, year).

    Returns (project_id, inserted_new).
    """
    init_db(db_path)
    dedupe_key = make_dedupe_key(record.title, record.hackathon_name, record.year)
    created_at = record.created_at or datetime.now(timezone.utc).isoformat()
    # Flagged projects must NOT publish generated content sections
    sections_to_store = (
        [] if record.verification_status == "flagged" else [s.model_dump() for s in record.content_sections]
    )

    with get_connection(db_path) as conn:
        existing = conn.execute(
            "SELECT id FROM projects WHERE dedupe_key = ?", (dedupe_key,)
        ).fetchone()
        if existing:
            conn.execute(
                """
                UPDATE projects SET
                    award = ?,
                    award_tier = ?,
                    category = ?,
                    subtitle = ?,
                    short_description = ?,
                    technologies_json = ?,
                    reading_time_minutes = ?,
                    content_sections_json = ?,
                    original_url = ?,
                    github_url = ?,
                    demo_url = ?,
                    source_json = ?,
                    verification_status = ?,
                    verification_score = ?,
                    verification_notes = ?,
                    processing_mode = ?,
                    featured = ?
                WHERE dedupe_key = ?
                """,
                (
                    record.award,
                    record.award_tier,
                    record.category,
                    record.subtitle,
                    record.short_description,
                    json.dumps(record.technologies),
                    record.reading_time_minutes,
                    json.dumps(sections_to_store),
                    record.original_url,
                    record.github_url,
                    record.demo_url,
                    json.dumps(record.source.model_dump()),
                    record.verification_status,
                    record.verification_score,
                    record.verification_notes,
                    record.processing_mode,
                    1 if record.featured else 0,
                    dedupe_key,
                ),
            )
            return existing["id"], False

        conn.execute(
            """
            INSERT INTO projects (
                id, dedupe_key, title, hackathon_name, year, award, award_tier,
                category, subtitle, short_description, technologies_json,
                reading_time_minutes, content_sections_json, original_url,
                github_url, demo_url, source_json, verification_status,
                verification_score, verification_notes, processing_mode,
                featured, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record.id,
                dedupe_key,
                record.title,
                record.hackathon_name,
                record.year,
                record.award,
                record.award_tier,
                record.category,
                record.subtitle,
                record.short_description,
                json.dumps(record.technologies),
                record.reading_time_minutes,
                json.dumps(sections_to_store),
                record.original_url,
                record.github_url,
                record.demo_url,
                json.dumps(record.source.model_dump()),
                record.verification_status,
                record.verification_score,
                record.verification_notes,
                record.processing_mode,
                1 if record.featured else 0,
                created_at,
            ),
        )
        return record.id, True


def query_projects(
    *,
    search: str | None = None,
    hackathon: str | None = None,
    year: int | None = None,
    technology: str | None = None,
    category: str | None = None,
    award: str | None = None,
    featured_only: bool = False,
    include_flagged: bool = False,
    db_path: Path | None = None,
) -> tuple[list[ProjectSummary], list[int], list[str]]:
    init_db(db_path)
    clauses: list[str] = []
    params: list[object] = []

    if not include_flagged:
        clauses.append("verification_status = 'approved'")

    if hackathon:
        clauses.append("LOWER(hackathon_name) LIKE ?")
        params.append(f"%{hackathon.strip().lower()}%")

    if year is not None:
        clauses.append("year = ?")
        params.append(year)

    if category:
        clauses.append("LOWER(category) = ?")
        params.append(category.strip().lower())

    if award:
        clauses.append("(LOWER(award) LIKE ? OR LOWER(award_tier) = ?)")
        aw = award.strip().lower()
        params.extend([f"%{aw}%", aw])

    if featured_only:
        clauses.append("featured = 1")

    if search:
        q = f"%{search.strip().lower()}%"
        clauses.append(
            "(LOWER(title) LIKE ? OR LOWER(short_description) LIKE ? "
            "OR LOWER(hackathon_name) LIKE ? OR LOWER(technologies_json) LIKE ? "
            "OR LOWER(award) LIKE ? OR LOWER(category) LIKE ?)"
        )
        params.extend([q, q, q, q, q, q])

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    sql = f"SELECT * FROM projects {where_sql} ORDER BY featured DESC, year DESC, created_at DESC"

    with get_connection(db_path) as conn:
        rows = conn.execute(sql, params).fetchall()
        all_rows = conn.execute(
            "SELECT year, award FROM projects WHERE verification_status = 'approved'"
        ).fetchall()

    records = [_row_to_record(r) for r in rows]

    # Exact case-insensitive technology filtering over JSON array
    if technology:
        target = technology.strip().lower()
        records = [
            rec
            for rec in records
            if any(target in tech.lower() for tech in rec.technologies)
        ]

    available_years = sorted({int(r["year"]) for r in all_rows}, reverse=True)
    available_awards = sorted({str(r["award"]) for r in all_rows})

    return [_record_to_summary(rec) for rec in records], available_years, available_awards


def get_project_by_id(
    project_id: str,
    include_flagged: bool = False,
    db_path: Path | None = None,
) -> ProjectRecord | None:
    init_db(db_path)
    with get_connection(db_path) as conn:
        if include_flagged:
            row = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
        else:
            row = conn.execute(
                "SELECT * FROM projects WHERE id = ? AND verification_status = 'approved'",
                (project_id,),
            ).fetchone()
    return _row_to_record(row) if row else None


def list_hackathons(db_path: Path | None = None) -> list[HackathonSummary]:
    init_db(db_path)
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT hackathon_name, year FROM projects WHERE verification_status = 'approved'"
        ).fetchall()

    grouped: dict[str, set[int]] = {}
    counts: dict[str, int] = {}
    for row in rows:
        name = str(row["hackathon_name"])
        grouped.setdefault(name, set()).add(int(row["year"]))
        counts[name] = counts.get(name, 0) + 1

    return [
        HackathonSummary(
            name=name,
            project_count=counts[name],
            years=sorted(years, reverse=True),
        )
        for name, years in sorted(grouped.items(), key=lambda item: (-counts[item[0]], item[0]))
    ]


def list_categories(db_path: Path | None = None) -> list[CategorySummary]:
    init_db(db_path)
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT category, technologies_json FROM projects WHERE verification_status = 'approved'"
        ).fetchall()

    cat_counts: dict[str, int] = {}
    tech_counts: dict[str, int] = {}
    for row in rows:
        cat = str(row["category"]).strip()
        if cat:
            cat_counts[cat] = cat_counts.get(cat, 0) + 1
        for tech in json.loads(row["technologies_json"] or "[]"):
            t = str(tech).strip()
            if t:
                tech_counts[t] = tech_counts.get(t, 0) + 1

    result: list[CategorySummary] = [
        CategorySummary(name=name, count=cnt, kind="category")
        for name, cnt in sorted(cat_counts.items(), key=lambda x: (-x[1], x[0]))
    ]
    result.extend(
        CategorySummary(name=name, count=cnt, kind="technology")
        for name, cnt in sorted(tech_counts.items(), key=lambda x: (-x[1], x[0]))
    )
    return result
