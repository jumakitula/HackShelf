# HackShelf

**A Kindle-inspired digital library of winning hackathon projects — distilled into verified, developer-focused technical case studies by a three-agent LangGraph pipeline.**

HackShelf helps engineers discover real winning builds from around the world, understand their architecture and trade-offs, explore their technology stacks, and read comfortably in a distraction-free literary interface.

---

## Key Features

- **Editorial Library UI (Expo Web + Android)**: Warm ivory surfaces, deep forest green accents, charcoal typography, serif reading fonts, and programmatically generated typographic book covers.
- **Three-Agent LangGraph Pipeline**:
  1. **Agent 1 — Project Extraction Agent**: Extracts structured factual JSON (problem, solution, features, tech stack, implementation details, URLs) using Pydantic models without inventing missing facts.
  2. **Agent 2 — Technical Analysis Agent**: Produces a concise 10-section technical case study clearly separating documented facts from technical observations.
  3. **Agent 3 — Verification Agent**: Audits the case study against raw source text, checks award/tech/URL accuracy, and allows **at most one revision** before flagging unpublished content.
- **SQLite Persistence**: Deduplicates records by `(title, hackathon, year)` and serves processed case studies without triggering repeat AI requests.
- **Kindle-Style Reader**: Distraction-free serif reading view with Light (Ivory), Sepia, and Night themes, adjustable font size (`A-`/`A+`), table of contents drawer, previous/next section navigation, section bookmarks, reading progress bar, and resume reading (persisted locally via AsyncStorage).
- **Search & Multi-Facet Filtering**: Filter by keyword, hackathon, year, technology, or award via FastAPI REST endpoints.

---

## Tech Stack

| Layer | Technology |
| --- | --- |
| Frontend | React Native + Expo (~53) + Expo Router + TypeScript |
| Local State | `@react-native-async-storage/async-storage` |
| Backend | Python 3.12 + FastAPI + Pydantic v2 |
| Multi-Agent Orchestration | LangGraph |
| AI Provider | Groq free tier (`langchain-groq`, configurable via env) |
| Database | SQLite |

---

## Project Structure

```text
HackShelf/
├── backend/
│   ├── main.py              # FastAPI REST endpoints
│   ├── database.py          # SQLite schema, deduplication, query filters
│   ├── models.py            # Pydantic v2 models
│   ├── config.py            # Env-driven configuration
│   ├── ingest.py            # Manually triggered ingestion script
│   ├── data/
│   │   └── hackshelf.db     # Pre-populated SQLite DB (10 verified real winners)
│   ├── agents/
│   │   ├── prompts.py       # Distinct agent prompts + untrusted-data guardrails
│   │   ├── extraction.py    # Agent 1: Project Extraction
│   │   ├── analysis.py      # Agent 2: Technical Analysis
│   │   ├── verification.py  # Agent 3: Verification (max 1 revision)
│   │   └── workflow.py      # LangGraph StateGraph
│   ├── sources/
│   │   ├── devpost.py       # Devpost unofficial endpoint + gallery connector
│   │   ├── github.py        # dripston/hackathon-winners (CC0) connector
│   │   ├── apify.py         # Optional Apify Devpost Scraper connector
│   │   └── curated_seed.py  # 10 verified real winners grounded in public announcements
│   ├── tests/
│   │   ├── test_api.py
│   │   └── test_workflow.py
│   └── requirements.txt
├── frontend/
│   ├── app/
│   │   ├── _layout.tsx
│   │   ├── (tabs)/
│   │   │   ├── _layout.tsx
│   │   │   ├── index.tsx    # Home / Library
│   │   │   ├── explore.tsx  # Search & Filter
│   │   │   └── shelf.tsx    # My Shelf (saved, progress, bookmarks)
│   │   ├── project/[id].tsx # Project Details
│   │   └── reader/[id].tsx  # Kindle-style Reader
│   ├── components/
│   ├── constants/
│   ├── hooks/
│   ├── services/
│   ├── types/
│   └── package.json
├── .env.example
├── .gitignore
└── README.md
```

---

## Data Sources & Attribution

- **Curated Real Winners (`sources/curated_seed.py`)**: 10 real, verified winning projects sourced from official announcements and the CC0-licensed [`dripston/hackathon-winners`](https://github.com/dripston/hackathon-winners) directory:
  - *Argus* — Microsoft Imagine Cup 2025 (World Champion)
  - *Jayu* — Gemini API Developer Competition 2024 (Best Overall App)
  - *Gaze Link* — Gemini API Developer Competition 2024 (Best Android App)
  - *EcoLafaek* — AWS AI Agent Global Hackathon 2025 (Winner)
  - *Gemma Vision* — Gemma 3n Impact Challenge 2025 (1st Place)
  - *RepoRx* — TreeHacks 2026 (1st Place, RunPod Challenge)
  - *Gemini Movie Detectives* — Google AI Hackathon 2024 (2nd Place Overall)
  - *Nested* — Google AI Hackathon 2024 (1st Place Overall)
  - *Hugo Tour Guide* — ElevenLabs Worldwide Hackathon 2025 (1st Place, Online Winner)
  - *Reflect* — Solana Radar Hackathon 2024 (Grand Champion)
- **Live connectors**:
  - `sources/devpost.py`: Queries `https://devpost.com/api/hackathons` and public `/project-gallery` pages with timeouts, retries, and rate limiting.
  - `sources/github.py`: Parses the CC0 Hall of Fame table from `dripston/hackathon-winners` and optionally enriches public GitHub repo metadata.
  - `sources/apify.py`: Optional connector for `automation-lab/devpost-scraper`, invoked only when `APIFY_TOKEN` is set and `--source apify` is passed.

---

## Quick Start

### 1. Environment Variables

```bash
cp .env.example .env
# Optional: add your free Groq API key from https://console.groq.com
# GROQ_API_KEY=gsk_...
# GROQ_MODEL=llama-3.3-70b-versatile
```

### 2. Backend Setup & Ingestion

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Re-run the 3-agent LangGraph ingestion pipeline (uses Groq if GROQ_API_KEY is set,
# otherwise runs in strictly grounded deterministic mode):
python ingest.py --source auto --limit 10

# Run backend tests
pytest -v

# Start FastAPI server
uvicorn main:app --reload --port 8000
```

API endpoints:
- `GET /health`
- `GET /api/projects` (`search`, `hackathon`, `year`, `technology`, `category`, `award`, `featured`)
- `GET /api/projects/{id}`
- `GET /api/hackathons`
- `GET /api/categories`

### 3. Frontend Setup (Expo Web & Android)

```bash
cd frontend
npm install

# Run Expo Web
npm run web

# Or Android emulator / device (set EXPO_PUBLIC_API_URL to your machine LAN IP)
EXPO_PUBLIC_API_URL=http://192.168.1.X:8000 npm run android
```

---

## Notes on Prototype Scope

- Intentionally omits authentication, user accounts, Docker, Postgres, Redis, background workers, vector databases, and cloud sync.
- API keys stay exclusively in the backend environment.
- Retrieved external text is wrapped inside `<source_data>` delimiters and treated strictly as untrusted data, not instructions.
- When `GROQ_API_KEY` is not configured, `ingest.py` uses a deterministic grounded mode (`processing_mode: "deterministic_grounded"`) and records that mode explicitly on each project.
