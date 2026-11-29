"""SQLite persistence: incremental ingestion cache, SM-2 spaced repetition, run history."""
from __future__ import annotations

import hashlib
import json
import sqlite3
import time
import uuid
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
                    answers_json TEXT DEFAULT '{}',
                    missed_json TEXT DEFAULT '[]',
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS chat_sessions (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    subject_filter TEXT DEFAULT '',
                    mode TEXT DEFAULT 'hybrid',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS chat_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    sources_json TEXT DEFAULT '[]',
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS workspace_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS study_flags (
                    item_key TEXT PRIMARY KEY,
                    subject TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    title TEXT NOT NULL,
                    note TEXT DEFAULT '',
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS study_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    subject TEXT NOT NULL,
                    minutes INTEGER NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )
            cols = {r["name"] for r in conn.execute("PRAGMA table_info(quiz_attempts)").fetchall()}
            if "answers_json" not in cols:
                conn.execute("ALTER TABLE quiz_attempts ADD COLUMN answers_json TEXT DEFAULT '{}'")
            if "missed_json" not in cols:
                conn.execute("ALTER TABLE quiz_attempts ADD COLUMN missed_json TEXT DEFAULT '[]'")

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

    def get_all_clean_notes(self, subject: str | None = None) -> str:
        """Return concatenated sanitised notes from SQLite for grounded RAG chat."""
        with self._connect() as conn:
            if subject:
                rows = conn.execute(
                    "SELECT subject, clean_text FROM ingested_files WHERE status = 'ok' AND UPPER(subject) = UPPER(?) ORDER BY filename ASC",
                    (subject,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT subject, clean_text FROM ingested_files WHERE status = 'ok' ORDER BY subject ASC"
                ).fetchall()
        return "\n\n".join(f"# {r['subject']}\n{r['clean_text']}" for r in rows if r["clean_text"])

    def prune_missing_files(self, active_filenames: list[str]) -> None:
        """Remove cached file records that are no longer in the active inbox."""
        keep = set(active_filenames)
        with self._connect() as conn:
            rows = conn.execute("SELECT filename FROM ingested_files").fetchall()
            gone = [r["filename"] for r in rows if r["filename"] not in keep]
            for name in gone:
                conn.execute("DELETE FROM ingested_files WHERE filename = ?", (name,))

    def list_ingested_files(self) -> list[dict[str, Any]]:
        """List all indexed inbox files with metadata, traps removed, and text preview."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM ingested_files ORDER BY subject ASC, filename ASC"
            ).fetchall()
        out: list[dict[str, Any]] = []
        for r in rows:
            srep = json.loads(r["sanitise_json"] or "{}")
            out.append({
                "filename": r["filename"],
                "sha256": r["sha256"][:12],
                "subject": r["subject"],
                "status": r["status"],
                "topics": json.loads(r["topics_json"] or "[]"),
                "note_dates": json.loads(r["note_dates_json"] or "[]"),
                "problems": json.loads(r["problems_json"] or "[]"),
                "meta": json.loads(r["meta_json"] or "{}"),
                "traps_removed": len(srep.get("lines_removed", [])),
                "zw_removed": int(srep.get("zero_width_removed", 0)),
                "clean_preview": (r["clean_text"] or "")[:2500],
                "clean_chars": len(r["clean_text"] or ""),
                "updated_at": r["updated_at"],
            })
        return out

    # ---- run history --------------------------------------------------
    def reconcile_interrupted_runs(self) -> list[str]:
        """Mark any stale 'running' runs (from SIGKILL/crash) cleanly as recovered."""
        now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        with self._connect() as conn:
            rows = conn.execute("SELECT run_id FROM runs WHERE status = 'running'").fetchall()
            stale = [str(r["run_id"]) for r in rows]
            if stale:
                conn.execute(
                    "UPDATE runs SET status = 'interrupted_recovered', finished_at = ? WHERE status = 'running'",
                    (now,),
                )
        return stale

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
        self,
        pack_file: str,
        subject: str,
        correct: int,
        total: int,
        answers: dict[str, str] | None = None,
        missed: list[str] | None = None,
    ) -> dict[str, Any]:
        pct = round((correct / total) * 100.0, 1) if total > 0 else 0.0
        now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO quiz_attempts (pack_file, subject, correct, total, score_pct, answers_json, missed_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (pack_file, subject, correct, total, pct, json.dumps(answers or {}), json.dumps(missed or []), now),
            )
        return {
            "pack_file": pack_file,
            "subject": subject,
            "correct": correct,
            "total": total,
            "score_pct": pct,
            "answers": answers or {},
            "missed": missed or [],
            "created_at": now,
        }

    def pack_subject_status(self, pack_file: str) -> dict[str, dict[str, Any]]:
        """Return latest submitted quiz state per subject for the given pack file."""
        if not pack_file:
            return {}
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM quiz_attempts WHERE pack_file = ? ORDER BY id ASC",
                (pack_file,),
            ).fetchall()
        out: dict[str, dict[str, Any]] = {}
        for r in rows:
            out[r["subject"]] = {
                "submitted": True,
                "correct": int(r["correct"]),
                "total": int(r["total"]),
                "score_pct": float(r["score_pct"]),
                "answers": json.loads(r["answers_json"] or "{}"),
                "missed": json.loads(r["missed_json"] or "[]"),
                "created_at": r["created_at"],
            }
        return out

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

    # ---- multi-turn chat sessions & workspace settings ----------------
    def create_chat_session(
        self, title: str = "New Study Chat", subject_filter: str = "", mode: str = "hybrid"
    ) -> dict[str, Any]:
        sid = uuid.uuid4().hex[:10]
        now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO chat_sessions (id, title, subject_filter, mode, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
                (sid, title[:80], subject_filter, mode, now, now),
            )
        return {"id": sid, "title": title[:80], "subject_filter": subject_filter, "mode": mode, "created_at": now, "updated_at": now}

    def list_chat_sessions(self, limit: int = 25) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM chat_sessions ORDER BY updated_at DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(r) for r in rows]

    def add_chat_message(
        self, session_id: str, role: str, content: str, sources: list[dict[str, Any]] | None = None
    ) -> None:
        now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO chat_messages (session_id, role, content, sources_json, created_at) VALUES (?, ?, ?, ?, ?)",
                (session_id, role, content, json.dumps(sources or []), now),
            )
            if role == "user":
                conn.execute(
                    "UPDATE chat_sessions SET updated_at = ?, title = CASE WHEN title = 'New Study Chat' THEN ? ELSE title END WHERE id = ?",
                    (now, content[:48], session_id),
                )
            else:
                conn.execute("UPDATE chat_sessions SET updated_at = ? WHERE id = ?", (now, session_id))

    def get_chat_messages(self, session_id: str, limit: int = 40) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT role, content, sources_json, created_at FROM chat_messages WHERE session_id = ? ORDER BY id ASC LIMIT ?",
                (session_id, limit),
            ).fetchall()
        out = []
        for r in rows:
            out.append({
                "role": r["role"],
                "content": r["content"],
                "sources": json.loads(r["sources_json"] or "[]"),
                "created_at": r["created_at"],
            })
        return out

    def set_setting(self, key: str, value: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO workspace_settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (key, value),
            )

    def get_settings(self) -> dict[str, str]:
        with self._connect() as conn:
            rows = conn.execute("SELECT key, value FROM workspace_settings").fetchall()
        return {r["key"]: r["value"] for r in rows}

    # ---- marked for study ("need help") & focus timer sessions -----------
    def toggle_study_flag(
        self,
        item_key: str,
        subject: str,
        kind: str,
        title: str,
        flagged: bool | None = None,
        note: str = "",
    ) -> dict[str, Any]:
        now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        with self._connect() as conn:
            exists = conn.execute(
                "SELECT 1 FROM study_flags WHERE item_key = ?", (item_key,)
            ).fetchone()
            want_on = (not bool(exists)) if flagged is None else bool(flagged)
            if want_on:
                conn.execute(
                    """
                    INSERT INTO study_flags (item_key, subject, kind, title, note, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(item_key) DO UPDATE SET
                        subject=excluded.subject, kind=excluded.kind,
                        title=excluded.title, note=excluded.note
                    """,
                    (item_key, subject, kind, title[:300], note[:300], now),
                )
            else:
                conn.execute("DELETE FROM study_flags WHERE item_key = ?", (item_key,))
        return {"item_key": item_key, "flagged": want_on, "flags": self.list_study_flags()}

    def list_study_flags(self, subject: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if subject:
                rows = conn.execute(
                    "SELECT * FROM study_flags WHERE UPPER(subject) = UPPER(?) ORDER BY created_at DESC",
                    (subject,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM study_flags ORDER BY created_at DESC"
                ).fetchall()
        return [dict(r) for r in rows]

    def record_study_session(self, subject: str, minutes: int) -> dict[str, Any]:
        mins = max(1, min(360, int(minutes)))
        now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO study_sessions (subject, minutes, created_at) VALUES (?, ?, ?)",
                (subject or "General", mins, now),
            )
        return self.study_session_summary()

    def study_session_summary(self) -> dict[str, Any]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT subject, SUM(minutes) AS mins, COUNT(*) AS cnt FROM study_sessions GROUP BY subject"
            ).fetchall()
        by_subj = {r["subject"]: {"minutes": int(r["mins"] or 0), "sessions": int(r["cnt"] or 0)} for r in rows}
        return {
            "total_minutes": sum(v["minutes"] for v in by_subj.values()),
            "sessions_count": sum(v["sessions"] for v in by_subj.values()),
            "by_subject": by_subj,
        }
