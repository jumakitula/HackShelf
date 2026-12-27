"""API and SQLite filtering tests for HackShelf."""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import main
from database import upsert_project
from agents.workflow import process_project
from sources.curated_seed import load_curated_real_winners


def test_health_and_listings_return_projects(tmp_path: Path, monkeypatch) -> None:
    db_file = tmp_path / "test_hackshelf.db"
    monkeypatch.setattr("database.DATABASE_PATH", db_file)
    monkeypatch.setattr("main.DATABASE_PATH", db_file)

    for raw in load_curated_real_winners()[:3]:
        record = process_project(raw, use_llm=False, featured=(raw.title == "Argus"))
        upsert_project(record, db_path=db_file)
        # Re-inserting same project must deduplicate rather than duplicate
        _, inserted = upsert_project(record, db_path=db_file)
        assert inserted is False

    client = TestClient(main.app)

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["projects_count"] == 3

    all_projects = client.get("/api/projects")
    assert all_projects.status_code == 200
    body = all_projects.json()
    assert body["total"] == 3

    filtered = client.get("/api/projects", params={"search": "Argus"})
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 1
    assert filtered.json()["items"][0]["title"] == "Argus"

    by_tech = client.get("/api/projects", params={"technology": "Gemini"})
    assert by_tech.status_code == 200
    assert by_tech.json()["total"] == 2

    project_id = filtered.json()["items"][0]["id"]
    detail = client.get(f"/api/projects/{project_id}")
    assert detail.status_code == 200
    assert len(detail.json()["content_sections"]) >= 6

    missing = client.get("/api/projects/does-not-exist-2099")
    assert missing.status_code == 404

    hacks = client.get("/api/hackathons")
    assert hacks.status_code == 200
    assert len(hacks.json()) >= 2

    cats = client.get("/api/categories")
    assert cats.status_code == 200
    assert any(c["kind"] == "technology" for c in cats.json())
