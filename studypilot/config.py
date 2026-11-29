"""Configuration loading and validation for StudyPilot."""
from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path


def load_dotenv(path: Path = Path(".env")) -> None:
    """Read key=value pairs from .env without overriding existing env vars."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, _, value = line.partition("=")
            os.environ.setdefault(key.strip(), value.strip().strip("'\""))


def load_manifest(path: Path = Path(".agentware.toml")) -> dict:
    """Load .agentware.toml metadata if present."""
    if not path.exists():
        return {}
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def collect_secrets() -> list[str]:
    """Return configured API keys/secrets for trace & output redaction."""
    keys = ("GEMINI_API_KEY", "MODEL_API_KEY", "OPENAI_API_KEY")
    return [os.environ[k].strip() for k in keys if os.environ.get(k, "").strip()]


@dataclass
class RunConfig:
    inbox: Path = Path("inbox")
    output: Path = Path("output")
    exam_date: str | None = None
    exam_dates: str | None = None
    start_date: str | None = None
    max_steps: int = 200
    mark_done: str | None = None
    watch: bool = False
    watch_interval: float = 10.0
    serve: bool = False
    gui: bool = False
    port: int = 8765
    force: bool = False
    no_pack: bool = False
    replay: bool = False
    daily_cap: int = 8
    secrets: list[str] = field(default_factory=collect_secrets)

    def resolved_start(self, fallback: date | None = None) -> date | None:
        return fallback
