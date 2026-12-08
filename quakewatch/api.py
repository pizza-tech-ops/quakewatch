from __future__ import annotations

import os
import pathlib
from typing import Any, Dict, List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from quakewatch.fetch import DEFAULT_DAYS, DEFAULT_MIN_MAG, fetch_quakes
from quakewatch.store import connect, list_quakes, upsert_quakes

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIR = pathlib.Path(__file__).resolve().parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


def db_path() -> str:
    return os.environ.get("QUAKEWATCH_DB", "quakes.db")


@app.get("/")
def index():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.get("/quakes")
def get_quakes(
    min_mag: float = DEFAULT_MIN_MAG,
    days: int = DEFAULT_DAYS,
    refresh: bool = False,
) -> List[Dict[str, Any]]:
    conn = connect(db_path())
    try:
        if refresh:
            fresh = fetch_quakes(days=days, min_mag=min_mag)
            upsert_quakes(conn, fresh)
        return list_quakes(conn, min_mag=min_mag, days=days)
    finally:
        conn.close()
