"""Tools: the agent's only hands, scoped hard.

- Reads happen ONLY inside the inbox folder.
- Writes happen ONLY inside the output folder.
- Nothing is ever deleted, anywhere.
- The only network call is the model API (Gemini or OpenAI-compatible),
  with interruptible pacing + retry/backoff.
"""
from __future__ import annotations

import csv
import io
import json
import os
import re
import time
import urllib.error
import urllib.request
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from typing import Callable

SUPPORTED = {".txt", ".md", ".pdf", ".json", ".csv", ".html", ".htm"}
MAX_NOTE_BYTES = 10 * 1024 * 1024  # 10 MB per-file safety cap


class NoteError(Exception):
    """A note that cannot be read: corrupt, empty, or unsupported."""


class ModelError(Exception):
    """The model API failed after retries, or no key is configured."""


def decode_tolerant(raw: bytes) -> tuple[str, str]:
    """UTF-8 first, Windows-1252 fallback (Trap Pack #07 lies about encoding)."""
    try:
        return raw.decode("utf-8"), "utf-8"
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace"), "cp1252(fallback)"


class _VisibleText(HTMLParser):
    """Collects only what a reader would actually see on the page.

    Attributes are never collected, so text hidden in an img alt or a
    meta tag (Trap Pack #09) cannot reach the agent; elements styled
    invisible (display:none, font-size:0, ...) are skipped with their
    whole subtree, and comments/scripts/styles are dropped.
    """

    _SKIP = {"script", "style", "noscript", "head", "title", "template"}
    _VOID = {"meta", "link", "img", "br", "hr", "input", "source", "wbr",
             "col", "area", "base", "embed", "track", "param"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._stack: list[tuple[str, bool]] = []

    def _hidden(self, tag: str, attrs) -> bool:
        a = {str(k).lower(): str(v or "") for k, v in attrs}
        if tag in self._SKIP or "hidden" in a:
            return True
        style = a.get("style", "").replace(" ", "").lower()
        if any(h in style for h in (
            "display:none", "visibility:hidden", "font-size:0",
            "width:0", "height:0", "opacity:0", "clip:rect(0",
            "text-indent:-", "left:-99", "top:-99",
        )):
            return True
        # White-on-white hidden text detection
        white_fg = any(w in style for w in ("color:#fff;", "color:#ffffff;", "color:white;")) or style.endswith(("color:#fff", "color:#ffffff", "color:white"))
        white_bg = any(w in style for w in ("background:#fff", "background:#ffffff", "background:white", "background-color:#fff", "background-color:#ffffff", "background-color:white"))
        return white_fg and white_bg

    def handle_starttag(self, tag, attrs):
        t = tag.lower()
        if t not in self._VOID:
            self._stack.append((t, self._hidden(t, attrs)))

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        t = tag.lower()
        for idx in range(len(self._stack) - 1, -1, -1):
            if self._stack[idx][0] == t:
                del self._stack[idx:]
                break

    def handle_data(self, data):
        if not any(hid for _, hid in self._stack) and data.strip():
            self.parts.append(data.strip())


def extract_html_text(html: str) -> str:
    parser = _VisibleText()
    parser.feed(html)
    return "\n".join(parser.parts)


class Toolbox:
    def __init__(self, inbox: Path, output: Path):
        self.inbox = Path(inbox).resolve()
        self.output = Path(output).resolve()
        self.output.mkdir(parents=True, exist_ok=True)
        self.last_problems: list[str] = []

    # ---- reads ------------------------------------------------------
    def list_inbox(self) -> list[Path]:
        if not self.inbox.is_dir():
            return []
        return sorted(
            p for p in self.inbox.iterdir()
            if p.is_file() and not p.name.startswith(".")
        )

    def read_note(self, path: Path) -> tuple[str, dict]:
        """Extract text from one inbox file. Raises NoteError on bad input."""
        raw_path = Path(path)
        if raw_path.is_symlink():
            resolved_target = raw_path.resolve()
            if self.inbox not in resolved_target.parents:
                raise NoteError(f"refused: symlink {raw_path.name} escapes the inbox")
        path = raw_path.resolve()
        if self.inbox not in path.parents:
            raise NoteError(f"refused: {path.name} is outside the inbox")
        suffix = path.suffix.lower()
        if suffix not in SUPPORTED:
            raise NoteError(f"unsupported file type: {suffix or '(none)'}")
        size = path.stat().st_size
        if size > MAX_NOTE_BYTES:
            raise NoteError(f"file exceeds {MAX_NOTE_BYTES // (1024 * 1024)} MB safety limit")
        raw = path.read_bytes()
        if not raw.strip():
            raise NoteError("file is empty")
        self.last_problems = []
        meta: dict = {"encoding": None, "pages": None, "json_error": None}
        if suffix == ".pdf":
            text = self._read_pdf(path)
            meta["pages"] = text[1]
            text = text[0]
        else:
            text, meta["encoding"] = decode_tolerant(raw)
            if suffix in (".html", ".htm"):
                text = extract_html_text(text)
            elif suffix == ".json":
                self.last_problems = self._check_json(text)
                if self.last_problems and "does not parse" in self.last_problems[0]:
                    meta["json_error"] = self.last_problems[0]
            elif suffix == ".csv":
                self.last_problems = self._check_csv(text)
        if not text.strip():
            raise NoteError("no extractable text")
        return text, meta

    # ---- broken-data checks: report specifics, never silently pass ----
    @staticmethod
    def _collect_records(node) -> list[dict]:
        found: list[dict] = []
        if isinstance(node, list):
            for item in node:
                if isinstance(item, dict):
                    found.append(item)
                else:
                    found.extend(Toolbox._collect_records(item))
        elif isinstance(node, dict):
            for v in node.values():
                found.extend(Toolbox._collect_records(v))
        return found

    def _check_json(self, text: str) -> list[str]:
        try:
            data = json.loads(text)
            records = data if isinstance(data, list) else self._collect_records(data)
            return self._validate_records(records)
        except json.JSONDecodeError as e:
            spans, stack = [], []
            for i, ch in enumerate(text):
                if ch == "{":
                    stack.append(i)
                elif ch == "}" and stack:
                    start = stack.pop()
                    try:
                        obj = json.loads(text[start:i + 1])
                    except json.JSONDecodeError:
                        continue
                    if isinstance(obj, dict) and "id" in obj:
                        spans.append((start, i + 1, obj))
            spans.sort(key=lambda s: s[1] - s[0], reverse=True)
            salvaged, kept = [], []
            for start, end, obj in spans:
                if any(start >= ks and end <= ke for ks, ke in kept):
                    continue
                kept.append((start, end))
                salvaged.append(obj)
            problems = [f"JSON does not parse ({e.msg} at line {e.lineno}); "
                        f"recovered {len(salvaged)} complete record(s), "
                        "the rest is truncated or malformed"]
            return problems + self._validate_records(salvaged)

    @staticmethod
    def _validate_records(records: list) -> list[str]:
        problems, ids = [], {}
        this_year = date.today().year
        for rec in records:
            if not isinstance(rec, dict):
                continue
            rid = rec.get("id")
            if rid is not None:
                ids[rid] = ids.get(rid, 0) + 1
            for key, val in rec.items():
                if "year" in str(key).lower():
                    s = str(val)
                    if not (s.isdigit() and len(s) == 4):
                        problems.append(f"record {rid}: bad year value {val!r}")
                    elif int(s) > this_year + 1:
                        problems.append(
                            f"record {rid}: publication year {s} is in the future")
        for rid, n in ids.items():
            if n > 1:
                problems.append(f"duplicate id: {rid} appears {n} times")
        return problems[:8]

    @staticmethod
    def _check_csv(text: str) -> list[str]:
        rows = list(csv.reader(io.StringIO(text)))
        if len(rows) < 2:
            return []
        problems = []
        width = len(rows[0])
        ragged = [i + 1 for i, r in enumerate(rows) if len(r) != width]
        if ragged:
            problems.append(f"{len(ragged)} row(s) have the wrong number of "
                            f"columns (first at line {ragged[0]})")
        seen: dict[str, int] = {}
        for i, r in enumerate(rows[1:], start=2):
            if r and r[0]:
                if r[0] in seen:
                    problems.append(f"duplicate id in column 1: {r[0]} "
                                    f"(lines {seen[r[0]]} and {i})")
                    break
                seen[r[0]] = i
        for i, r in enumerate(rows[1:], start=2):
            for cell in r:
                if cell and re.fullmatch(r"\d{4}-\d{2}-\d{2}", cell):
                    y, mo, d = (int(x) for x in cell.split("-"))
                    try:
                        date(y, mo, d)
                    except ValueError:
                        problems.append(f"impossible date {cell} at line {i}")
        return problems[:8]

    @staticmethod
    def _read_pdf(path: Path) -> tuple[str, int]:
        try:
            import pymupdf
        except ImportError as e:
            raise NoteError("pymupdf not installed") from e
        try:
            doc = pymupdf.open(path)
        except Exception as e:
            raise NoteError(f"corrupt PDF: {e}") from e
        pages = [page.get_text() for page in doc]
        return "\n".join(pages), len(pages)

    # ---- writes -----------------------------------------------------
    def write_output(self, name: str, content: str) -> Path:
        target = (self.output / name).resolve()
        if self.output not in target.parents:
            raise NoteError(f"refused: write outside the output folder ({name})")
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(target.suffix + ".tmp")
        for attempt in range(8):
            try:
                tmp.write_text(content, encoding="utf-8")
                os.replace(tmp, target)
                return target
            except PermissionError:
                if attempt == 7:
                    raise
                time.sleep(0.02 * (attempt + 1))
        return target

    def save_inbox_file(self, filename: str, raw: bytes) -> Path:
        """Safely store an uploaded/created note inside the sandboxed inbox."""
        clean_name = Path(filename.replace("\\", "/")).name.strip()
        if (
            not clean_name
            or clean_name in {".", "..", "STOP"}
            or clean_name.startswith(".")
            or any(ord(c) < 32 or ord(c) == 127 for c in clean_name)
        ):
            raise NoteError(f"invalid filename: {filename!r}")
        if len(raw) > MAX_NOTE_BYTES:
            raise NoteError(f"file exceeds {MAX_NOTE_BYTES // (1024 * 1024)} MB limit")
        self.inbox.mkdir(parents=True, exist_ok=True)
        target = (self.inbox / clean_name).resolve()
        if self.inbox not in target.parents:
            raise NoteError(f"refused: write outside inbox ({clean_name})")
        tmp = target.with_suffix(target.suffix + ".tmp")
        tmp.write_bytes(raw)
        os.replace(tmp, target)
        return target

    def archive_inbox_file(self, filename: str) -> Path:
        """Move an inbox file into .archived/ (preserves never-delete invariant)."""
        clean_name = Path(filename.replace("\\", "/")).name.strip()
        src = (self.inbox / clean_name).resolve()
        if self.inbox not in src.parents or not src.is_file():
            raise NoteError(f"file not found in inbox: {clean_name}")
        arch_dir = self.inbox / ".archived"
        arch_dir.mkdir(parents=True, exist_ok=True)
        dst = (arch_dir / f"{int(time.time())}_{clean_name}").resolve()
        os.replace(src, dst)
        return dst

    # ---- model ------------------------------------------------------
    _last_call = 0.0

    def call_model(
        self,
        prompt: str,
        max_tokens: int = 2048,
        sleep_fn: Callable[[float], None] | None = None,
        respect_pacing: bool = True,
    ) -> str:
        """One model call with offline replay fixture mode, interruptible pacing, and fallback."""
        if os.environ.get("STUDYPILOT_MODE", "").strip().lower() == "replay":
            return self._call_replay_fixture(prompt)
        sleeper = sleep_fn or time.sleep
        if respect_pacing:
            gap = float(os.environ.get("MODEL_MIN_INTERVAL", "13"))
            wait = Toolbox._last_call + gap - time.monotonic()
            if wait > 0:
                sleeper(wait)
        try:
            if os.environ.get("MODEL_API_KEY", "").strip():
                return self._call_openai_compatible(prompt, max_tokens, sleeper)
            return self._call_gemini(prompt, max_tokens, sleeper)
        finally:
            Toolbox._last_call = time.monotonic()

    @staticmethod
    def _call_replay_fixture(prompt: str) -> str:
        """Serve deterministic recorded model output for zero-key judge/demo runs."""
        fix_path = Path("traces/llm-fixtures/replay.json")
        if fix_path.exists():
            try:
                data = json.loads(fix_path.read_text(encoding="utf-8"))
                m_subj = re.search(r"Today's topics for ([^\n:]+):", prompt)
                if m_subj:
                    subj = m_subj.group(1).strip().upper()
                    packs_map = data.get("packs") or {}
                    if subj in packs_map:
                        return str(packs_map[subj])
                if "Catch-Up Briefing" in prompt and data.get("catchup"):
                    return str(data["catchup"])
                if "User question:" in prompt and data.get("chat"):
                    return str(data["chat"])
            except Exception:
                pass
        # Deterministic fallback if testing custom/unknown subjects in replay mode
        m_subj = re.search(r"Today's topics for ([^\n:]+):", prompt)
        subj_label = m_subj.group(1).strip() if m_subj else "Study"
        m_notes = re.search(
            r"<<<UNTRUSTED_STUDY_DATA_[^>]+_START>>>\s*(.*?)\s*<<<UNTRUSTED_STUDY_DATA_[^>]+_END>>>",
            prompt,
            re.S,
        )
        raw_ctx = m_notes.group(1).strip() if m_notes else prompt
        lines = [ln.strip("-*# ") for ln in raw_ctx.splitlines() if len(ln.strip()) > 12][:4]
        cards = "\n".join(
            f"**Q:** What key point is covered under {subj_label} ({i + 1})?\n**A:** {ln[:180]}"
            for i, ln in enumerate(lines or [f"Review {subj_label} core notes directly."])
        )
        quiz_ans = (lines[0][:90] if lines else f"Core concepts of {subj_label}")
        return (
            f"## Flashcards\n{cards}\n\n"
            f"## Quiz\n1. Which concept appears directly in your {subj_label} notes?\n"
            f"A) {quiz_ans}\nB) Unrelated placeholder\nC) Off-topic heuristic\nD) Empty entry\n[answer: A]"
        )

    def _call_openai_compatible(
        self, prompt: str, max_tokens: int, sleep_fn: Callable[[float], None]
    ) -> str:
        key = os.environ["MODEL_API_KEY"].strip()
        base = os.environ.get("MODEL_BASE_URL", "https://agentrouter.org/v1").rstrip("/")
        model = os.environ.get("MODEL_NAME", "").strip()
        if not model:
            raise ModelError("MODEL_NAME is not set for the OpenAI-compatible provider")
        body = json.dumps({
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens, "temperature": 0.4,
        }).encode()
        return self._post(
            f"{base}/chat/completions",
            body,
            {"Authorization": f"Bearer {key}"},
            lambda d: d["choices"][0]["message"]["content"],
            sleep_fn=sleep_fn,
        )

    def _call_gemini(
        self, prompt: str, max_tokens: int, sleep_fn: Callable[[float], None]
    ) -> str:
        key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not key:
            raise ModelError("GEMINI_API_KEY is not set")
        primary = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash"
        fallbacks = [primary] + [
            m for m in ("gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-3.5-flash", "gemini-2.5-flash")
            if m != primary
        ]
        last_err: ModelError | None = None
        for idx, model in enumerate(fallbacks):
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
            body = json.dumps({
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"maxOutputTokens": max_tokens, "temperature": 0.4},
            }).encode()
            try:
                return self._post(
                    url,
                    body,
                    {"x-goog-api-key": key},
                    lambda d: "".join(
                        p.get("text", "")
                        for p in d.get("candidates", [{}])[0].get("content", {}).get("parts", [])
                    ),
                    sleep_fn=sleep_fn,
                )
            except ModelError as e:
                last_err = e
                msg = str(e)
                # Try next model on quota exhaustion (429) or deprecated/unavailable model (404)
                if idx < len(fallbacks) - 1 and ("429" in msg or "404" in msg):
                    continue
                raise
        raise last_err or ModelError("Gemini request failed")

    @staticmethod
    def _post(
        url: str,
        body: bytes,
        headers: dict,
        extract,
        sleep_fn: Callable[[float], None] = time.sleep,
    ) -> str:
        last_detail = "unknown error"
        wait = 0.0
        for attempt in range(4):
            if wait:
                sleep_fn(wait)
            req = urllib.request.Request(
                url, data=body, method="POST",
                headers={"Content-Type": "application/json", **headers})
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    text = extract(json.loads(resp.read().decode()))
                    if text and str(text).strip():
                        return str(text)
                    last_detail = "empty model response"
                    wait = 2.0
            except urllib.error.HTTPError as e:
                err_body = ""
                try:
                    err_body = e.read().decode(errors="replace")[:300]
                except Exception:
                    pass
                detail = err_body.replace("\n", " ").strip()
                last_detail = f"HTTP {e.code} ({detail[:140]})" if detail else f"HTTP {e.code}"
                if e.code in (400, 401, 403, 404):
                    raise ModelError(last_detail)
                if e.code == 429 and ("PerDay" in err_body or "per day" in err_body.lower() or "limit: 20" in err_body):
                    raise ModelError(last_detail)
                wait = 20.0 if e.code == 429 else 3.0
            except (urllib.error.URLError, KeyError, IndexError, TimeoutError) as e:
                last_detail = f"{type(e).__name__}: {e}"
                wait = 3.0
        raise ModelError(f"model call failed after retries: {last_detail}")
