import os
from contextlib import contextmanager
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

import psycopg
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://hospital:hospital@localhost:5432/hospital_ops",
)


def _normalize_database_url(url: str) -> str:
    """Ensure cloud Postgres URLs (Neon/Render) use SSL when needed."""
    if not url:
        return url

    # Neon/Render often provide postgres:// — psycopg accepts postgresql://
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://") :]

    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))

    is_cloud = any(
        part in host
        for part in (
            "neon.tech",
            "render.com",
            "amazonaws.com",
            "supabase.co",
            "railway.app",
        )
    )
    if is_cloud and "sslmode" not in query:
        query["sslmode"] = "require"

    return urlunparse(parsed._replace(query=urlencode(query)))


@contextmanager
def get_connection():
    conn = psycopg.connect(_normalize_database_url(DATABASE_URL))
    try:
        yield conn
    finally:
        conn.close()
