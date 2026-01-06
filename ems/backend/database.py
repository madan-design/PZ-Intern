import psycopg2
from contextlib import contextmanager
from backend.config import DB_URL


@contextmanager
def get_connection():
    conn = psycopg2.connect(DB_URL)
    try:
        yield conn
    finally:
        conn.close()


def run_query(sql: str, params=None):
    """Run a SELECT query and return list of dict rows."""
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(sql, params or ())
        cols = [d[0] for d in cur.description]
        rows = [dict(zip(cols, r)) for r in cur.fetchall()]
        cur.close()
    return rows


def fetch_one(sql: str, params=None):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(sql, params or ())
        row = cur.fetchone()
        cur.close()
    return row
