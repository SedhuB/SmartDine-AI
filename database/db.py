"""
SQLite persistence layer.
Pure data access — no Streamlit, no LLM logic here.
"""
import sqlite3
import json
from contextlib import contextmanager
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import DB_PATH


SCHEMA = """
CREATE TABLE IF NOT EXISTS restaurants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    rating REAL DEFAULT 0,
    price_level INTEGER DEFAULT 2,          -- 1=₹, 2=₹₹, 3=₹₹₹
    cuisine TEXT,
    popular_dishes TEXT,                    -- comma-separated
    image_url TEXT,
    is_open INTEGER DEFAULT 1,
    has_parking INTEGER DEFAULT 0,
    address TEXT
);

CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    restaurant_id INTEGER NOT NULL,
    review_text TEXT NOT NULL,
    FOREIGN KEY (restaurant_id) REFERENCES restaurants (id)
);
"""


@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_connection() as conn:
        conn.executescript(SCHEMA)


def insert_restaurant(conn, data: dict) -> int:
    cur = conn.execute(
        """INSERT INTO restaurants
           (name, latitude, longitude, rating, price_level, cuisine,
            popular_dishes, image_url, is_open, has_parking, address)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            data["name"], data["latitude"], data["longitude"],
            data.get("rating", 0), data.get("price_level", 2),
            data.get("cuisine", ""), data.get("popular_dishes", ""),
            data.get("image_url", ""), int(data.get("is_open", 1)),
            int(data.get("has_parking", 0)), data.get("address", ""),
        ),
    )
    return cur.lastrowid


def insert_review(conn, restaurant_id: int, review_text: str):
    conn.execute(
        "INSERT INTO reviews (restaurant_id, review_text) VALUES (?, ?)",
        (restaurant_id, review_text),
    )


def get_all_restaurants() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM restaurants").fetchall()
        return [dict(r) for r in rows]


def get_reviews_for_restaurant(restaurant_id: int) -> list[str]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT review_text FROM reviews WHERE restaurant_id = ?",
            (restaurant_id,),
        ).fetchall()
        return [r["review_text"] for r in rows]


def restaurant_count() -> int:
    with get_connection() as conn:
        return conn.execute("SELECT COUNT(*) AS c FROM restaurants").fetchone()["c"]


if __name__ == "__main__":
    init_db()
    print(f"Database initialized at {DB_PATH}")
