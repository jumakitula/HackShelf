"""Optional Apify Devpost Scraper connector.

Only invoked when APIFY_TOKEN is set and the user explicitly chooses --source apify.
Free tier allowance ($5/mo platform credits) is sufficient for small batches (e.g., 10 projects).
"""

from __future__ import annotations

import httpx

from config import APIFY_TOKEN, HTTP_TIMEOUT_SECONDS
from models import RawProjectData, SourceInfo

APIFY_ACTOR_ENDPOINT = (
    "https://api.apify.com/v2/acts/automation-lab~devpost-scraper/run-sync-get-dataset-items"
)


def is_apify_configured() -> bool:
    return bool(APIFY_TOKEN)


def discover_apify_winners(limit: int = 10) -> list[RawProjectData]:
    """Run the optional Apify Devpost Scraper actor when APIFY_TOKEN is configured."""
    if not APIFY_TOKEN:
        return []

    payload = {
        "maxItems": max(1, min(limit, 20)),
        "winnersOnly": True,
    }
    try:
        with httpx.Client(timeout=max(HTTP_TIMEOUT_SECONDS, 60.0)) as client:
            resp = client.post(
                APIFY_ACTOR_ENDPOINT,
                params={"token": APIFY_TOKEN},
                json=payload,
            )
            resp.raise_for_status()
            items = resp.json()
    except Exception:
        return []

    results: list[RawProjectData] = []
    for item in items if isinstance(items, list) else []:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title") or "").strip()
        url = str(item.get("url") or "").strip()
        if not title or not url:
            continue
        hackathon = str(item.get("hackathon") or "Devpost Hackathon").strip()
        award = str(item.get("award") or "Winner").strip()
        year = int(item.get("year") or 2025)
        techs = [str(t).strip() for t in (item.get("technologies") or []) if str(t).strip()]
        description = str(item.get("description") or "").strip()
        results.append(
            RawProjectData(
                raw_id=f"apify:{title.lower().replace(' ', '-')}:{year}",
                title=title,
                hackathon_name=hackathon,
                year=year,
                award=award,
                award_tier="category_winner",
                raw_text=f"Overview: {description}\nTechnologies:\n" + "\n".join(f"- {t}" for t in techs),
                technologies_hint=techs,
                original_url=url,
                github_url=item.get("githubUrl"),
                demo_url=item.get("demoUrl"),
                source=SourceInfo(
                    source_name="apify_devpost_scraper",
                    source_url="https://apify.com/automation-lab/devpost-scraper",
                    license_note="Collected via Apify free-tier actor run.",
                ),
            )
        )
        if len(results) >= limit:
            break
    return results
