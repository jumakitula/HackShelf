"""FastAPI REST backend for HackShelf."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from config import CORS_ORIGINS, DATABASE_PATH, GROQ_API_KEY, GROQ_MODEL
from database import (
    get_project_by_id,
    init_db,
    list_categories,
    list_hackathons,
    query_projects,
)
from models import (
    CategorySummary,
    HackathonSummary,
    ProjectRecord,
    ProjectsResponse,
)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(
    title="HackShelf API",
    description="Digital library API serving verified technical case studies of winning hackathon projects.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS + ["*"],
    allow_credentials=False,
    allow_methods=["GET", "OPTIONS"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check() -> dict[str, object]:
    items, years, _ = query_projects()
    return {
        "status": "ok",
        "service": "hackshelf-backend",
        "projects_count": len(items),
        "years": years,
        "database_path": str(DATABASE_PATH.name),
        "llm_configured": bool(GROQ_API_KEY),
        "llm_model": GROQ_MODEL if GROQ_API_KEY else None,
    }


@app.get("/api/projects", response_model=ProjectsResponse)
def get_projects(
    search: str | None = Query(default=None, description="Search title, description, hackathon, or tech"),
    hackathon: str | None = Query(default=None, description="Filter by hackathon name"),
    year: int | None = Query(default=None, ge=2000, le=2100, description="Filter by year"),
    technology: str | None = Query(default=None, description="Filter by technology tag"),
    category: str | None = Query(default=None, description="Filter by library category"),
    award: str | None = Query(default=None, description="Filter by award name or tier"),
    featured: bool = Query(default=False, description="Return only featured projects"),
) -> ProjectsResponse:
    items, available_years, available_awards = query_projects(
        search=search,
        hackathon=hackathon,
        year=year,
        technology=technology,
        category=category,
        award=award,
        featured_only=featured,
    )
    return ProjectsResponse(
        items=items,
        total=len(items),
        available_years=available_years,
        available_awards=available_awards,
    )


@app.get("/api/projects/{project_id}", response_model=ProjectRecord)
def get_project(project_id: str) -> ProjectRecord:
    record = get_project_by_id(project_id)
    if record is None:
        raise HTTPException(status_code=404, detail=f"Project '{project_id}' not found.")
    return record


@app.get("/api/hackathons", response_model=list[HackathonSummary])
def get_hackathons() -> list[HackathonSummary]:
    return list_hackathons()


@app.get("/api/categories", response_model=list[CategorySummary])
def get_categories() -> list[CategorySummary]:
    return list_categories()
