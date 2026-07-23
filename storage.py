from __future__ import annotations

import json
import sqlite3
from pathlib import Path


SCHEMA = """
CREATE TABLE IF NOT EXISTS interviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company TEXT NOT NULL DEFAULT '',
    position TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT '待沟通',
    source_url TEXT NOT NULL DEFAULT '',
    recruiter TEXT NOT NULL DEFAULT '',
    interview_time TEXT NOT NULL DEFAULT '',
    salary TEXT NOT NULL DEFAULT '',
    location TEXT NOT NULL DEFAULT '',
    match_score INTEGER NOT NULL DEFAULT 0,
    jd_summary TEXT NOT NULL DEFAULT '',
    required_skills TEXT NOT NULL DEFAULT '[]',
    missing_skills TEXT NOT NULL DEFAULT '[]',
    opening_message TEXT NOT NULL DEFAULT '',
    interview_questions TEXT NOT NULL DEFAULT '[]',
    preparation_plan TEXT NOT NULL DEFAULT '[]',
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


class InterviewStore:
    def __init__(self, db_path: str | Path = "data/job_agent.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as conn:
            conn.execute(SCHEMA)

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def save(self, record: dict) -> int:
        json_fields = {
            "required_skills",
            "missing_skills",
            "interview_questions",
            "preparation_plan",
        }
        fields = [
            "company",
            "position",
            "status",
            "source_url",
            "recruiter",
            "interview_time",
            "salary",
            "location",
            "match_score",
            "jd_summary",
            "required_skills",
            "missing_skills",
            "opening_message",
            "interview_questions",
            "preparation_plan",
            "notes",
        ]
        defaults = {"status": "待沟通", "match_score": 0}
        values = []
        for field in fields:
            value = record.get(field, defaults.get(field, ""))
            if field in json_fields:
                value = json.dumps(value or [], ensure_ascii=False)
            values.append(value)

        placeholders = ", ".join("?" for _ in fields)
        with self.connect() as conn:
            cursor = conn.execute(
                f"INSERT INTO interviews ({', '.join(fields)}) VALUES ({placeholders})",
                values,
            )
            return int(cursor.lastrowid)

    def list_all(self) -> list[dict]:
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM interviews ORDER BY updated_at DESC, id DESC"
            ).fetchall()
        return [dict(row) for row in rows]

    def update_status(self, record_id: int, status: str) -> None:
        with self.connect() as conn:
            conn.execute(
                "UPDATE interviews SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (status, record_id),
            )
