"""Devpost unofficial endpoint connector with rate limits, timeouts, and winner filtering."""

from __future__ import annotations

import re
import time
from typing import Any

import httpx

from config import HTTP_MAX_RETRIES, HTTP_TIMEOUT_SECONDS, RATE_LIMIT_SECONDS
from models import RawProjectData, SourceInfo

DEVPOST_HACKATHONS_URL = "https://devpost.com/api/hackathons"
HEADERS = {
    "User-Agent": "HackShelf-Prototype/1.0 (educational hackathon case study reader)"
}


def _get_json(url: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    last_exc: Exception | None = None
    for attempt in range(HTTP_MAX_RETRIES + 1):
        try:
            with httpx.Client(timeout=HTTP_TIMEOUT_SECONDS, headers=HEADERS, follow_redirects=True) as client:
                resp = client.get(url, params=params)
                resp.raise_for_status()
                return resp.json()
        except Exception as exc:
            last_exc = exc
            if attempt < HTTP_MAX_RETRIES:
                time.sleep(RATE_LIMIT_SECONDS * (attempt + 1))
    raise RuntimeError(f"Devpost request failed for {url}: {last_exc}") from last_exc


def fetch_ended_hackathons(limit: int = 10) -> list[dict[str, Any]]:
    """Fetch ended hackathons from Devpost's unofficial JSON listing endpoint."""
    data = _get_json(
        DEVPOST_HACKATHONS_URL,
        params={
            "status[]": "ended",
            "order_by": "prize-amount",
            "per_page": max(1, min(limit, 25)),
        },
    )
    hackathons = data.get("hackathons", [])
    return [h for h in hackathons if isinstance(h, dict)][:limit]


def _extract_year(text: str, default: int = 2025) -> int:
    match = re.search(r"\b(20\d{2})\b", text or "")
    return int(match.group(1)) if match else default


def fetch_winners_from_gallery(hackathon_url: str, hackathon_name: str, year: int, limit: int = 5) -> list[RawProjectData]:
    """Fetch public winning submissions from a Devpost hackathon project gallery.

    Respects rate limits and skips gracefully if the gallery structure changes or is unavailable.
    """
    base = hackathon_url.rstrip("/")
    gallery_url = f"{base}/project-gallery"
    time.sleep(RATE_LIMIT_SECONDS)

    try:
        with httpx.Client(timeout=HTTP_TIMEOUT_SECONDS, headers=HEADERS, follow_redirects=True) as client:
            resp = client.get(gallery_url)
            resp.raise_for_status()
            html = resp.text
    except Exception:
        return []

    # Look for software links inside gallery cards that carry a winner badge
    winner_blocks = re.findall(
        r'<a[^>]+href="(https://devpost\.com/software/[^"]+)"[^>]*>.*?winner.*?</a>',
        html,
        re.IGNORECASE | re.DOTALL,
    )
    seen: set[str] = set()
    results: list[RawProjectData] = []
    for url in winner_blocks:
        clean_url = url.split("?")[0]
        if clean_url in seen:
            continue
        seen.add(clean_url)
        slug = clean_url.rstrip("/").split("/")[-1]
        title = slug.replace("-", " ").title()
        results.append(
            RawProjectData(
                raw_id=f"devpost:{slug}",
                title=title,
                hackathon_name=hackathon_name,
                year=year,
                award="Hackathon Winner",
                award_tier="category_winner",
                raw_text=(
                    f"Overview: Winning project discovered via Devpost gallery for {hackathon_name} ({year}).\n"
                    f"Original project page: {clean_url}"
                ),
                technologies_hint=[],
                original_url=clean_url,
                source=SourceInfo(
                    source_name="devpost_gallery",
                    source_url=gallery_url,
                    license_note="Public Devpost hackathon gallery listing; links preserved.",
                ),
            )
        )
        if len(results) >= limit:
            break
    return results


def discover_devpost_winners(limit: int = 10) -> list[RawProjectData]:
    """Discover ended Devpost hackathons and collect winning project references."""
    collected: list[RawProjectData] = []
    hackathons = fetch_ended_hackathons(limit=8)
    for item in hackathons:
        url = str(item.get("url") or "").strip()
        title = str(item.get("title") or "").strip()
        if not url or not title:
            continue
        year = _extract_year(str(item.get("submission_period_dates") or title), default=2025)
        winners = fetch_winners_from_gallery(url, title, year, limit=max(1, limit - len(collected)))
        collected.extend(winners)
        if len(collected) >= limit:
            break
    return collected[:limit]
