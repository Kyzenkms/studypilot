"""Live monitoring, interruptible kill switch, and atomic status heartbeat."""
from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path
from typing import Any


class KilledError(Exception):
    """Raised immediately when a STOP file or programmatic kill switch triggers."""


class KillSwitch:
    """Checks STOP files (inbox/STOP, output/STOP) and an optional Event.

    Sleeps are sliced into 0.25s intervals so a kill switch dropped during
    free-tier model pacing or backoff halts the agent almost immediately.
    """

    def __init__(self, stop_paths: list[Path], event: threading.Event | None = None):
        self.stop_paths = [Path(p) for p in stop_paths]
        self.event = event or threading.Event()
        self.reason: str | None = None

    def is_triggered(self) -> bool:
        if self.event.is_set():
            self.reason = self.reason or "programmatic kill switch"
            return True
        for p in self.stop_paths:
            if p.exists():
                self.reason = f"STOP file present ({p.name})"
                return True
        return False

    def trip(self, reason: str = "dashboard kill switch") -> None:
        self.reason = reason
        self.event.set()

    def clear(self) -> None:
        self.reason = None
        self.event.clear()
        for p in self.stop_paths:
            if p.exists():
                try:
                    p.unlink()
                except OSError:
                    pass

    def check(self) -> None:
        if self.is_triggered():
            raise KilledError(self.reason or "STOP triggered")

    def sleep(self, seconds: float) -> None:
        """Interruptible sleep that aborts immediately if STOP appears."""
        if seconds <= 0:
            self.check()
            return
        deadline = time.monotonic() + seconds
        while True:
            self.check()
            rem = deadline - time.monotonic()
            if rem <= 0:
                return
            time.sleep(min(0.25, rem))


class LiveMonitor:
    """Maintains an atomic JSON heartbeat in output/status.json for live UI & tooling."""

    def __init__(self, status_path: Path, run_id: str, max_steps: int):
        self.status_path = Path(status_path)
        self.status_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        self.state: dict[str, Any] = {
            "run_id": run_id,
            "phase": "initializing",
            "status": "running",
            "step": 0,
            "max_steps": max_steps,
            "current_file": None,
            "current_subject": None,
            "files_total": 0,
            "files_ok": 0,
            "files_skipped_cached": 0,
            "files_quarantined": 0,
            "traps_neutralised": 0,
            "zero_width_stripped": 0,
            "date_conflicts": 0,
            "subjects": [],
            "killed": False,
            "kill_reason": None,
            "exit_code": None,
            "started_at": now,
            "updated_at": now,
            "recent_events": [],
        }
        self._flush()

    def update(self, **fields: Any) -> None:
        with self._lock:
            self.state.update(fields)
            self.state["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
            self._flush()

    def record_event(self, event: str, detail: str = "") -> None:
        with self._lock:
            entry = {
                "ts": time.strftime("%H:%M:%S"),
                "event": event,
                "detail": detail[:140],
            }
            hist = self.state.setdefault("recent_events", [])
            hist.append(entry)
            if len(hist) > 30:
                del hist[:-30]
            self.state["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
            self._flush()

    def _flush(self) -> None:
        tmp = self.status_path.with_suffix(".json.tmp")
        payload = json.dumps(self.state, indent=2)
        for attempt in range(8):
            try:
                tmp.write_text(payload, encoding="utf-8")
                os.replace(tmp, self.status_path)
                return
            except PermissionError:
                if attempt == 7:
                    return
                time.sleep(0.02 * (attempt + 1))
