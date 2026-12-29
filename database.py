"""SQLite persistence for local assessment history."""
import sqlite3
import json
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent.parent / "copyright_checker.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                title TEXT NOT NULL,
                content_type TEXT NOT NULL,
                attention TEXT NOT NULL,
                score INTEGER NOT NULL,
                result_json TEXT NOT NULL
            )
        """)
        conn.commit()

def save_assessment(result: dict) -> int:
    with get_connection() as conn:
        cur = conn.execute("""
            INSERT INTO assessments
            (created_at, title, content_type, attention, score, result_json)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            result.get("created_at", datetime.now().isoformat()),
            result.get("title", "Untitled"),
            result.get("content_type", "Other"),
            result.get("attention", "Needs review"),
            int(result.get("score", 0)),
            json.dumps(result)
        ))
        conn.commit()
        return cur.lastrowid

def get_assessments(limit=200):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM assessments ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(row) for row in rows]

def get_assessment_by_id(assessment_id: int):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT result_json FROM assessments WHERE id = ?", (assessment_id,)
        ).fetchone()
    return json.loads(row["result_json"]) if row else None

def delete_assessment(assessment_id: int):
    with get_connection() as conn:
        conn.execute("DELETE FROM assessments WHERE id = ?", (assessment_id,))
        conn.commit()
