"""SQLite persistence: incremental ingestion cache, SM-2 spaced repetition, run history."""
from __future__ import annotations

import hashlib
import json
import sqlite3
import time
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Iterator


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


class StudyStore:
    """Thread-safe SQLite store for StudyPilot state, mastery, and incremental cache."""

    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path, timeout=10.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS ingested_files (
                    filename TEXT PRIMARY KEY,
                    sha256 TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    status TEXT NOT NULL,
                    topics_json TEXT NOT NULL,
                    note_dates_json TEXT NOT NULL,
                    problems_json TEXT NOT NULL,
                    sanitise_json TEXT NOT NULL,
                    meta_json TEXT NOT NULL,
                    clean_text TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS topic_mastery (
                    topic_key TEXT PRIMARY KEY,
                    subject TEXT NOT NULL,
                    topic TEXT NOT NULL,
                    ease_factor REAL NOT NULL DEFAULT 2.5,
                    interval_days INTEGER NOT NULL DEFAULT 1,
                    repetitions INTEGER NOT NULL DEFAULT 0,
                    last_score REAL,
                    due_date TEXT,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS runs (
                    run_id TEXT PRIMARY KEY,
                    started_at TEXT NOT NULL,
                    finished_at TEXT,
                    exit_code INTEGER,
                    status TEXT NOT NULL,
                    files_count INTEGER DEFAULT 0,
                    traps_count INTEGER DEFAULT 0,
                    summary_json TEXT DEFAULT '{}'
                );
                CREATE TABLE IF NOT EXISTS quiz_attempts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pack_file TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    correct INTEGER NOT NULL,
                    total INTEGER NOT NULL,
                    score_pct REAL NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )

    # ---- incremental file cache ---------------------------------------
    def get_cached_file(self, filename: str, sha256: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM ingested_files WHERE filename = ? AND sha256 = ?",
                (filename, sha256),
            ).fetchone()
            if not row:
                return None
            return {
                "filename": row["filename"],
                "sha256": row["sha256"],
                "subject": row["subject"],
                "status": row["status"],
                "topics": json.loads(row["topics_json"]),
                "note_dates": json.loads(row["note_dates_json"]),
                "problems": json.loads(row["problems_json"]),
                "sanitise": json.loads(row["sanitise_json"]),
                "meta": json.loads(row["meta_json"]),
                "clean_text": row["clean_text"],
            }

    def upsert_file(
        self,
        *,
        filename: str,
        sha256: str,
        subject: str,
        status: str,
        topics: list[str],
        note_dates: list[str],
        problems: list[str],
        sanitise: dict[str, Any],
        meta: dict[str, Any],
        clean_text: str,
    ) -> None:
        now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO ingested_files (
                    filename, sha256, subject, status, topics_json, note_dates_json,
                    problems_json, sanitise_json, meta_json, clean_text, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(filename) DO UPDATE SET
                    sha256 = excluded.sha256,
                    subject = excluded.subject,
                    status = excluded.status,
                    topics_json = excluded.topics_json,
                    note_dates_json = excluded.note_dates_json,
                    problems_json = excluded.problems_json,
                    sanitise_json = excluded.sanitise_json,
                    meta_json = excluded.meta_json,
                    clean_text = excluded.clean_text,
                    updated_at = excluded.updated_at
                """,
                (
                    filename,
                    sha256,
                    subject,
                    status,
                    json.dumps(topics),
                    json.dumps(note_dates),
                    json.dumps(problems),
                    json.dumps(sanitise),
                    json.dumps(meta),
                    clean_text,
                    now,
                ),
            )

    # ---- SM-2 spaced repetition & mastery -----------------------------
    def ensure_topic(self, subject: str, topic: str) -> None:
        key = f"{subject}: {topic}"
        now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR IGNORE INTO topic_mastery (
                    topic_key, subject, topic, ease_factor, interval_days,
                    repetitions, last_score, due_date, updated_at
                ) VALUES (?, ?, ?, 2.5, 1, 0, NULL, ?, ?)
                """,
                (key, subject, topic, date.today().isoformat(), now),
            )

    def record_review(self, subject: str, topic: str, quality: int, today: date | None = None) -> dict[str, Any]:
        """Update SM-2 spaced repetition state. quality is 0..5 (0-2 = weak/reset, 3-5 = pass)."""
        quality = max(0, min(5, int(quality)))
        today = today or date.today()
        key = f"{subject}: {topic}"
        self.ensure_topic(subject, topic)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT ease_factor, interval_days, repetitions FROM topic_mastery WHERE topic_key = ?",
                (key,),
            ).fetchone()
            ease = float(row["ease_factor"])
            interval = int(row["interval_days"])
            reps = int(row["repetitions"])

            if quality < 3:
                reps = 0
                interval = 1
            else:
                if reps == 0:
                    interval = 1
                elif reps == 1:
                    interval = 3
                else:
                    interval = max(1, round(interval * ease))
                reps += 1

            ease = max(1.3, ease + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)))
            due = (today + timedelta(days=interval)).isoformat()
            score = round(quality / 5.0, 2)
            now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
            conn.execute(
                """
                UPDATE topic_mastery
                SET ease_factor = ?, interval_days = ?, repetitions = ?,
                    last_score = ?, due_date = ?, updated_at = ?
                WHERE topic_key = ?
                """,
                (ease, interval, reps, score, due, now, key),
            )
            return {
                "topic_key": key,
                "ease_factor": round(ease, 2),
                "interval_days": interval,
                "repetitions": reps,
                "last_score": score,
                "due_date": due,
            }

    def get_priority_scores(self, today: date | None = None) -> dict[str, float]:
        """Higher score = needs revision sooner (low mastery or overdue)."""
        today_iso = (today or date.today()).isoformat()
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM topic_mastery").fetchall()
        scores: dict[str, float] = {}
        for r in rows:
            score = 1.0
            if r["last_score"] is not None:
                score += max(0.0, 1.0 - float(r["last_score"])) * 3.0
            if r["due_date"] and r["due_date"] <= today_iso:
                score += 1.5
            if int(r["repetitions"]) == 0:
                score += 0.5
            scores[r["topic_key"]] = round(score, 2)
        return scores

    def list_mastery(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM topic_mastery ORDER BY COALESCE(last_score, 0.5) ASC, subject ASC"
            ).fetchall()
        return [dict(r) for r in rows]

    def get_all_clean_notes(self) -> str:
        """Return concatenated sanitised notes from SQLite for grounded RAG chat."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT subject, clean_text FROM ingested_files WHERE status = 'ok' ORDER BY subject ASC"
            ).fetchall()
        return "\n\n".join(f"# {r['subject']}\n{r['clean_text']}" for r in rows if r["clean_text"])

    # ---- run history --------------------------------------------------
    def start_run(self, run_id: str) -> None:
        now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO runs (run_id, started_at, status) VALUES (?, ?, 'running')",
                (run_id, now),
            )

    def finish_run(
        self,
        run_id: str,
        exit_code: int,
        status: str,
        files_count: int,
        traps_count: int,
        summary: dict[str, Any],
    ) -> None:
        now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE runs
                SET finished_at = ?, exit_code = ?, status = ?,
                    files_count = ?, traps_count = ?, summary_json = ?
                WHERE run_id = ?
                """,
                (now, exit_code, status, files_count, traps_count, json.dumps(summary), run_id),
            )

    def recent_runs(self, limit: int = 10) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM runs ORDER BY started_at DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(r) for r in rows]

    # ---- quiz monitoring ----------------------------------------------
    def record_quiz_attempt(
        self, pack_file: str, subject: str, correct: int, total: int
    ) -> dict[str, Any]:
        pct = round((correct / total) * 100.0, 1) if total > 0 else 0.0
        now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO quiz_attempts (pack_file, subject, correct, total, score_pct, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (pack_file, subject, correct, total, pct, now),
            )
        return {
            "pack_file": pack_file,
            "subject": subject,
            "correct": correct,
            "total": total,
            "score_pct": pct,
            "created_at": now,
        }

    def quiz_summary(self, limit: int = 20) -> dict[str, Any]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM quiz_attempts ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
            agg = conn.execute(
                "SELECT COUNT(*) AS attempts, COALESCE(AVG(score_pct), 0) AS avg_pct FROM quiz_attempts"
            ).fetchone()
        return {
            "attempts": int(agg["attempts"]) if agg else 0,
            "avg_pct": round(float(agg["avg_pct"]), 1) if agg else 0.0,
            "recent": [dict(r) for r in rows],
        }
