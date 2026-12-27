"""GitHub source connector for dripston/hackathon-winners (CC0-1.0) directory."""

from __future__ import annotations

import re
import time
from typing import Any

import httpx

from config import GITHUB_TOKEN, HTTP_MAX_RETRIES, HTTP_TIMEOUT_SECONDS, RATE_LIMIT_SECONDS
from models import RawProjectData, SourceInfo

RAW_README_URL = "https://raw.githubusercontent.com/dripston/hackathon-winners/main/README.md"
DIRECTORY_URL = "https://github.com/dripston/hackathon-winners"


def _github_headers() -> dict[str, str]:
    headers = {
        "User-Agent": "HackShelf-Prototype/1.0",
        "Accept": "application/vnd.github+json",
    }
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    return headers


def fetch_hall_of_fame_entries(limit: int = 10) -> list[dict[str, str]]:
    """Parse the Hall of Fame Markdown table from dripston/hackathon-winners."""
    last_exc: Exception | None = None
    content = ""
    for attempt in range(HTTP_MAX_RETRIES + 1):
        try:
            with httpx.Client(timeout=HTTP_TIMEOUT_SECONDS, headers=_github_headers(), follow_redirects=True) as client:
                resp = client.get(RAW_README_URL)
                resp.raise_for_status()
                content = resp.text
                break
        except Exception as exc:
            last_exc = exc
            if attempt < HTTP_MAX_RETRIES:
                time.sleep(RATE_LIMIT_SECONDS * (attempt + 1))
    if not content:
        raise RuntimeError(f"Failed to fetch dripston/hackathon-winners: {last_exc}") from last_exc

    hof_match = re.search(r"## .*?Hall of Fame(.*?)(?=\n## |\Z)", content, re.DOTALL)
    if not hof_match:
        return []

    rows = re.findall(
        r"^\|\s*\*\*([^*]+)\*\*\s*\|\s*([^|]+)\|\s*\[([^\]]+)\]\((https?://[^)]+)\)\s*\|",
        hof_match.group(1),
        re.MULTILINE,
    )
    entries: list[dict[str, str]] = []
    for title, summary, won_at, url in rows:
        entries.append(
            {
                "title": title.strip(),
                "summary": summary.strip(),
                "won_at": won_at.strip(),
                "url": url.strip(),
            }
        )
        if len(entries) >= limit:
            break
    return entries


def fetch_github_repo_metadata(repo_url: str) -> dict[str, Any] | None:
    """Fetch public GitHub repository metadata (stars, language, description, topics)."""
    match = re.match(r"https?://github\.com/([^/]+)/([^/?#]+)", repo_url.strip())
    if not match:
        return None
    owner, repo = match.group(1), match.group(2).removesuffix(".git")
    api_url = f"https://api.github.com/repos/{owner}/{repo}"
    try:
        with httpx.Client(timeout=HTTP_TIMEOUT_SECONDS, headers=_github_headers()) as client:
            resp = client.get(api_url)
            if resp.status_code != 200:
                return None
            return resp.json()
    except Exception:
        return None


def discover_github_hall_of_fame(limit: int = 10) -> list[RawProjectData]:
    """Convert Hall of Fame entries into RawProjectData records."""
    entries = fetch_hall_of_fame_entries(limit=limit)
    results: list[RawProjectData] = []
    for entry in entries:
        won_parts = [p.strip() for p in entry["won_at"].split(",")]
        hackathon_raw = won_parts[0]
        award = won_parts[1] if len(won_parts) > 1 else "Winner"
        year_match = re.search(r"\b(20\d{2})\b", entry["won_at"])
        year = int(year_match.group(1)) if year_match else 2025
        results.append(
            RawProjectData(
                raw_id=f"github-hof:{entry['title'].lower().replace(' ', '-')}",
                title=entry["title"],
                hackathon_name=re.sub(r"\s+20\d{2}$", "", hackathon_raw).strip(),
                year=year,
                award=award,
                award_tier="grand_prize" if any(k in award.lower() for k in ["champion", "grand", "overall", "1st"]) else "category_winner",
                raw_text=(
                    f"Overview: {entry['summary']}\n"
                    f"Award: {award} at {hackathon_raw}.\n"
                    f"Source Announcement: {entry['url']}"
                ),
                technologies_hint=[],
                original_url=entry["url"],
                source=SourceInfo(
                    source_name="github_dripston_hackathon_winners",
                    source_url=DIRECTORY_URL,
                    license_note="CC0 1.0 curated directory of real hackathon winners.",
                ),
            )
        )
    return results
