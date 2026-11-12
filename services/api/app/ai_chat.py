import json
import os
from typing import Any

from dotenv import load_dotenv
from google import genai

from .db import get_connection
from .kpis import fetch_kpis

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
# gemini-3.1-flash-lite works reliably with generateContent for new AI Studio keys
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
GEMINI_FALLBACK_MODEL = os.getenv("GEMINI_FALLBACK_MODEL", "gemini-3-flash-preview")


def build_analytics_context() -> dict[str, Any]:
    """Pull grounded hospital numbers from Postgres for the AI to explain."""
    sql_used: list[str] = []

    kpis = fetch_kpis()

    with get_connection() as conn:
        with conn.cursor() as cur:
            er_sql = """
                WITH days AS (
                  SELECT generate_series(
                    CURRENT_DATE - INTERVAL '13 days',
                    CURRENT_DATE,
                    INTERVAL '1 day'
                  )::date AS day
                )
                SELECT
                  d.day::text,
                  COALESCE(COUNT(e.id), 0)::int AS arrivals,
                  COALESCE(
                    ROUND(AVG(EXTRACT(EPOCH FROM (e.seen_at - e.arrived_at)) / 60.0))::int,
                    0
                  ) AS avg_wait_min,
                  COALESCE(SUM(CASE WHEN e.waiting_for_bed THEN 1 ELSE 0 END), 0)::int AS waiting_for_bed,
                  COALESCE(SUM(CASE WHEN e.left_without_being_seen THEN 1 ELSE 0 END), 0)::int AS lwbs
                FROM days d
                LEFT JOIN er_visits e ON e.arrived_at::date = d.day
                GROUP BY d.day
                ORDER BY d.day
            """
            sql_used.append(er_sql.strip())
            cur.execute(er_sql)
            er_trend = [
                {
                    "day": row[0],
                    "arrivals": row[1],
                    "avgWaitMin": row[2],
                    "waitingForBed": row[3],
                    "lwbs": row[4],
                }
                for row in cur.fetchall()
            ]

            compare_sql = """
                WITH daily AS (
                  SELECT
                    arrived_at::date AS day,
                    AVG(EXTRACT(EPOCH FROM (seen_at - arrived_at)) / 60.0) AS avg_wait_min,
                    COUNT(*)::int AS arrivals,
                    SUM(CASE WHEN waiting_for_bed THEN 1 ELSE 0 END)::int AS waiting_for_bed
                  FROM er_visits
                  WHERE seen_at IS NOT NULL
                    AND arrived_at::date >= CURRENT_DATE - INTERVAL '6 days'
                  GROUP BY 1
                )
                SELECT
                  ROUND(AVG(avg_wait_min) FILTER (
                    WHERE day >= CURRENT_DATE - INTERVAL '2 days'
                  )::numeric, 1) AS recent_3d_wait,
                  ROUND(AVG(avg_wait_min) FILTER (
                    WHERE day < CURRENT_DATE - INTERVAL '2 days'
                  )::numeric, 1) AS prior_3d_wait,
                  ROUND(AVG(arrivals) FILTER (
                    WHERE day >= CURRENT_DATE - INTERVAL '2 days'
                  )::numeric, 1) AS recent_3d_arrivals,
                  ROUND(AVG(arrivals) FILTER (
                    WHERE day < CURRENT_DATE - INTERVAL '2 days'
                  )::numeric, 1) AS prior_3d_arrivals,
                  ROUND(AVG(waiting_for_bed) FILTER (
                    WHERE day >= CURRENT_DATE - INTERVAL '2 days'
                  )::numeric, 1) AS recent_3d_boarding,
                  ROUND(AVG(waiting_for_bed) FILTER (
                    WHERE day < CURRENT_DATE - INTERVAL '2 days'
                  )::numeric, 1) AS prior_3d_boarding
                FROM daily
            """
            sql_used.append(compare_sql.strip())
            cur.execute(compare_sql)
            c = cur.fetchone()
            comparison = {
                "recent3DayAvgWaitMin": float(c[0] or 0),
                "prior3DayAvgWaitMin": float(c[1] or 0),
                "recent3DayAvgArrivals": float(c[2] or 0),
                "prior3DayAvgArrivals": float(c[3] or 0),
                "recent3DayAvgWaitingForBed": float(c[4] or 0),
                "prior3DayAvgWaitingForBed": float(c[5] or 0),
            }

            peak_sql = """
                SELECT
                  arrived_at::date::text AS day,
                  ROUND(AVG(EXTRACT(EPOCH FROM (seen_at - arrived_at)) / 60.0))::int AS avg_wait_min,
                  COUNT(*)::int AS arrivals
                FROM er_visits
                WHERE seen_at IS NOT NULL
                  AND arrived_at::date >= CURRENT_DATE - INTERVAL '13 days'
                GROUP BY 1
                ORDER BY avg_wait_min DESC, arrivals DESC
                LIMIT 3
            """
            sql_used.append(peak_sql.strip())
            cur.execute(peak_sql)
            peak_wait_days = [
                {"day": row[0], "avgWaitMin": row[1], "arrivals": row[2]}
                for row in cur.fetchall()
            ]

            beds_sql = """
                SELECT
                  ROUND(100.0 * SUM(CASE WHEN is_occupied THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0))::int,
                  SUM(CASE WHEN is_occupied THEN 1 ELSE 0 END)::int,
                  SUM(CASE WHEN NOT is_occupied THEN 1 ELSE 0 END)::int
                FROM beds
            """
            sql_used.append(beds_sql.strip())
            cur.execute(beds_sql)
            b = cur.fetchone()
            beds = {
                "occupancyPct": b[0] or 0,
                "occupied": b[1] or 0,
                "free": b[2] or 0,
            }

    return {
        "kpis": kpis,
        "erTrend14Days": er_trend,
        "waitComparison": comparison,
        "peakWaitDays": peak_wait_days,
        "beds": beds,
        "sqlUsed": sql_used,
    }


def _call_gemini(question: str, context: dict[str, Any]) -> tuple[str, str]:
    if not GEMINI_API_KEY or GEMINI_API_KEY == "your_key_here":
        raise RuntimeError(
            "GEMINI_API_KEY is missing. Add it to services/api/.env and restart the API."
        )

    system_rules = """
You are an operations analyst for a hospital dashboard demo.
Rules:
1) Use ONLY the provided JSON evidence. Do not invent numbers.
2) Explain in plain English (no medical jargon unless needed).
3) If the question is about wait time rising, compare recent vs prior days and mention arrivals / waiting-for-bed / occupancy if relevant.
4) Keep answer to 4-7 short sentences.
5) End with 1 practical next check for hospital ops staff.
6) This is synthetic demo data, not real patient care advice.
""".strip()

    prompt = f"""{system_rules}

Question: {question}

Evidence JSON:
{json.dumps(context, default=str)}
""".strip()

    client = genai.Client(api_key=GEMINI_API_KEY)

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
        )
        text = (getattr(response, "text", None) or "").strip()
        if text:
            return text, GEMINI_MODEL
        raise RuntimeError("Empty response from Gemini")
    except Exception as primary_exc:  # noqa: BLE001
        try:
            response = client.models.generate_content(
                model=GEMINI_FALLBACK_MODEL,
                contents=prompt,
            )
            text = (getattr(response, "text", None) or "").strip()
            if text:
                return text, GEMINI_FALLBACK_MODEL
            raise RuntimeError("Empty response from Gemini fallback")
        except Exception as fallback_exc:  # noqa: BLE001
            raise RuntimeError(
                f"Gemini failed. Primary ({GEMINI_MODEL}): {primary_exc}. "
                f"Fallback ({GEMINI_FALLBACK_MODEL}): {fallback_exc}"
            ) from fallback_exc


def answer_question(question: str) -> dict[str, Any]:
    cleaned = (question or "").strip()
    if not cleaned:
        raise ValueError("Question cannot be empty.")

    context = build_analytics_context()
    answer, model_used = _call_gemini(cleaned, context)

    return {
        "question": cleaned,
        "answer": answer,
        "model": model_used,
        "evidence": {
            "kpis": context["kpis"],
            "waitComparison": context["waitComparison"],
            "peakWaitDays": context["peakWaitDays"],
            "beds": context["beds"],
            "erTrend14Days": context["erTrend14Days"][-7:],  # last week for UI
        },
        "sqlUsed": context["sqlUsed"],
    }
