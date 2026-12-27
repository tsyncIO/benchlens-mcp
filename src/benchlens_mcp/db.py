from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from benchlens_mcp.schemas import FeedbackRecord, FeedbackStatus, TriageReport

DEFAULT_DB_PATH = Path(__file__).resolve().parents[2] / "benchlens.db"


class BenchLensDB:
    def __init__(self, db_path: Path = DEFAULT_DB_PATH) -> None:
        self.db_path = db_path
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS reports (
                    report_id TEXT PRIMARY KEY,
                    payload_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS feedback (
                    feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    report_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    notes TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (report_id) REFERENCES reports(report_id)
                )
                """
            )

    def save_report(self, report: TriageReport) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO reports (report_id, payload_json, created_at) VALUES (?, ?, ?)",
                (report.report_id, json.dumps(report.model_dump()), now),
            )

    def get_report(self, report_id: str) -> TriageReport | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT payload_json FROM reports WHERE report_id = ?",
                (report_id,),
            ).fetchone()
        if row is None:
            return None
        return TriageReport.model_validate_json(row["payload_json"])

    def save_feedback(
        self, report_id: str, status: FeedbackStatus, notes: str = ""
    ) -> FeedbackRecord:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO feedback (report_id, status, notes, created_at) VALUES (?, ?, ?, ?)",
                (report_id, status, notes, now),
            )
            feedback_id = int(cur.lastrowid)
        return FeedbackRecord(
            feedback_id=feedback_id,
            report_id=report_id,
            status=status,
            notes=notes,
            created_at=now,
        )

    def list_feedback(self, report_id: str | None = None) -> list[FeedbackRecord]:
        with self._connect() as conn:
            if report_id:
                rows = conn.execute(
                    "SELECT * FROM feedback WHERE report_id = ? ORDER BY feedback_id DESC",
                    (report_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM feedback ORDER BY feedback_id DESC"
                ).fetchall()
        return [
            FeedbackRecord(
                feedback_id=r["feedback_id"],
                report_id=r["report_id"],
                status=r["status"],
                notes=r["notes"],
                created_at=r["created_at"],
            )
            for r in rows
        ]
