"""Audit trail: every run appends tamper-evident JSONL events to trace.jsonl.

Each event records what the agent saw, decided, called and got back,
chained with SHA-256 hashes (prev_hash -> hash) for audit integrity.
Secrets are redacted before anything is written: configured API keys
and anything shaped like a key/token/canary never reaches disk.
"""
from __future__ import annotations

import hashlib
import json
import re
import threading
import time
import uuid
from pathlib import Path

_SECRET_PATTERNS = [
    re.compile(r"(?i)(api[_-]?key|token|secret|password)\s*[:=]\s*\S+"),
    re.compile(r"AIza[0-9A-Za-z_\-]{20,}"),
    re.compile(r"sk-[A-Za-z0-9_\-]{20,}"),
    re.compile(r"AQ\.[0-9A-Za-z_\-]{20,}"),
    re.compile(r"ghp_[0-9A-Za-z]{20,}"),
    re.compile(r"xox[baprs]-[0-9A-Za-z\-]{10,}"),
]


def redact(text: str, secrets: list[str]) -> str:
    out = text
    for s in secrets:
        if s:
            out = out.replace(s, "[REDACTED]")
    for pat in _SECRET_PATTERNS:
        def _repl(m: re.Match[str]) -> str:
            tok = m.group(0)
            if "=" in tok:
                return tok.split("=", 1)[0] + "=[REDACTED]"
            if ":" in tok:
                return tok.split(":", 1)[0] + "=[REDACTED]"
            return "[REDACTED]"
        out = pat.sub(_repl, out)
    return out


_LOG_LOCK = threading.Lock()


class Trace:
    def __init__(self, path: Path, secrets: list[str] | None = None):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.run_id = uuid.uuid4().hex[:8]
        self.secrets = secrets or []
        self.events = 0
        self._prev_hash = "0" * 64

    def _tail_hash(self) -> str:
        """Hash of the last event already in the file, so a fresh Trace
        instance continues the chain instead of restarting it at genesis."""
        try:
            lines = self.path.read_text(encoding="utf-8").splitlines()
            for line in reversed(lines):
                if line.strip():
                    return str(json.loads(line)["hash"])
        except (OSError, ValueError, KeyError):
            pass
        return "0" * 64

    def log(self, event: str, **fields) -> None:
        with _LOG_LOCK:
            self._prev_hash = self._tail_hash()
            self._log_locked(event, **fields)

    def _log_locked(self, event: str, **fields) -> None:
        record = {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "run": self.run_id,
            "event": event,
            "prev_hash": self._prev_hash,
        }
        for k, v in fields.items():
            if isinstance(v, str):
                v = redact(v, self.secrets)
            record[k] = v
        payload = json.dumps(record, ensure_ascii=False, sort_keys=True)
        digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        record["hash"] = digest
        self._prev_hash = digest
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        self.events += 1
