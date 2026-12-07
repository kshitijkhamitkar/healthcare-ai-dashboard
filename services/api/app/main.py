import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .ai_chat import answer_question
from .charts import fetch_charts
from .db import get_connection
from .kpis import fetch_kpis

app = FastAPI(title="Healthcare AI Dashboard API", version="0.3.0")


def _cors_origins() -> list[str]:
    raw = os.getenv("CORS_ORIGINS", "").strip()
    defaults = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
    if not raw:
        return defaults
    extras = [origin.strip() for origin in raw.split(",") if origin.strip()]
    # Preserve order, drop duplicates
    merged: list[str] = []
    for origin in defaults + extras:
        if origin not in merged:
            merged.append(origin)
    return merged


app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


@app.get("/")
def root():
    return {
        "name": "Healthcare AI Dashboard API",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
def health():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        return {"status": "ok", "database": "connected"}
    except Exception as exc:  # noqa: BLE001 - surface setup errors clearly for Day 2
        raise HTTPException(status_code=503, detail=f"database unavailable: {exc}") from exc


@app.get("/kpis")
def kpis():
    try:
        return {"kpis": fetch_kpis()}
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/charts")
def charts():
    try:
        return fetch_charts()
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/chat")
def chat(body: ChatRequest):
    try:
        return answer_question(body.question)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc
