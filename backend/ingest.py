"""Manually triggered HackShelf ingestion script.

Runs:
  Data Collection -> Extraction Agent -> Technical Analysis Agent -> Verification Agent -> SQLite

Usage:
  python ingest.py --source auto --limit 10
  python ingest.py --source curated --limit 10
  python ingest.py --source devpost --limit 10
  python ingest.py --source github --limit 10
  python ingest.py --source apify --limit 10
"""

from __future__ import annotations

import argparse
import sys
from typing import Iterable

from agents.workflow import process_project
from config import APIFY_TOKEN, GROQ_API_KEY, GROQ_MODEL
from database import init_db, upsert_project
from models import RawProjectData
from sources.apify import discover_apify_winners
from sources.curated_seed import load_curated_real_winners
from sources.devpost import discover_devpost_winners
from sources.github import discover_github_hall_of_fame


FEATURED_TITLES = {"Argus", "EcoLafaek", "RepoRx", "Gemma Vision"}


def deduplicate_raw(items: Iterable[RawProjectData]) -> list[RawProjectData]:
    seen: set[str] = set()
    unique: list[RawProjectData] = []
    for item in items:
        key = f"{item.title.strip().lower()}|{item.hackathon_name.strip().lower()}|{item.year}"
        if key in seen:
            continue
        seen.add(key)
        unique.append(item)
    return unique


def collect_projects(source: str, limit: int) -> list[RawProjectData]:
    collected: list[RawProjectData] = []

    if source in ("curated", "auto"):
        collected.extend(load_curated_real_winners())

    if source == "devpost":
        collected.extend(discover_devpost_winners(limit=limit))
    elif source == "github":
        collected.extend(discover_github_hall_of_fame(limit=limit))
    elif source == "apify":
        if not APIFY_TOKEN:
            print("[ingest] APIFY_TOKEN not set; skipping Apify source.", file=sys.stderr)
        else:
            collected.extend(discover_apify_winners(limit=limit))
    elif source == "auto" and len(collected) < limit:
        for name, fn in [
            ("github", discover_github_hall_of_fame),
            ("devpost", discover_devpost_winners),
        ]:
            try:
                more = fn(limit=limit - len(collected))
                print(f"[ingest] Retrieved {len(more)} extra records from {name}")
                collected.extend(more)
            except Exception as exc:
                print(f"[ingest] Source '{name}' unavailable ({exc}); continuing.")

    return deduplicate_raw(collected)[:limit]


def main() -> int:
    parser = argparse.ArgumentParser(description="Ingest winning hackathon projects into HackShelf SQLite DB.")
    parser.add_argument(
        "--source",
        choices=["auto", "curated", "devpost", "github", "apify"],
        default="auto",
        help="Data source strategy (default: auto)",
    )
    parser.add_argument("--limit", type=int, default=10, help="Max projects to process (default: 10)")
    parser.add_argument(
        "--no-llm",
        action="store_true",
        help="Use deterministic grounded mode even if GROQ_API_KEY is configured",
    )
    parser.add_argument("--dry-run", action="store_true", help="Process without writing to SQLite")
    args = parser.parse_args()

    use_llm = bool(GROQ_API_KEY) and not args.no_llm
    if use_llm:
        print(f"[ingest] Running 3-agent LangGraph workflow with Groq model '{GROQ_MODEL}'.")
    else:
        print(
            "[ingest] GROQ_API_KEY not set (or --no-llm passed). "
            "Running 3-agent LangGraph workflow in 'deterministic_grounded' mode."
        )

    raw_items = collect_projects(args.source, args.limit)
    if not raw_items:
        print("[ingest] No projects collected.", file=sys.stderr)
        return 1

    if not args.dry_run:
        init_db()

    approved_count = 0
    flagged_count = 0

    for idx, raw in enumerate(raw_items, start=1):
        print(f"[ingest] ({idx}/{len(raw_items)}) Processing: {raw.title} ({raw.hackathon_name} {raw.year})")
        try:
            record = process_project(
                raw,
                use_llm=use_llm,
                featured=raw.title in FEATURED_TITLES,
            )
        except Exception as exc:
            print(f"  -> ERROR processing {raw.title}: {exc}", file=sys.stderr)
            continue

        if record.verification_status == "approved":
            approved_count += 1
        else:
            flagged_count += 1

        if args.dry_run:
            print(
                f"  -> [dry-run] status={record.verification_status} score={record.verification_score} "
                f"sections={len(record.content_sections)} mode={record.processing_mode}"
            )
        else:
            project_id, inserted = upsert_project(record)
            action = "inserted" if inserted else "updated"
            print(
                f"  -> {action} id={project_id} status={record.verification_status} "
                f"score={record.verification_score} sections={len(record.content_sections)}"
            )

    print(f"[ingest] Done. Approved: {approved_count}, Flagged: {flagged_count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
