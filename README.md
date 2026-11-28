# StudyPilot

I built this for my first-semester exams. My notes are a mess — seven
subjects, some typed, some copied from friends, dates all over the place.
StudyPilot reads the folder, works out what has to be revised by when,
and gives me an adaptive day-by-day plan, flashcards, and a quiz for each
day, made only from my own notes.

Built for the **Agentware Hackathon** (27–30 Nov 2026). Pure Python 3.11+
with **one dependency (`PyMuPDF`)**. Works with Google Gemini by default,
or any OpenAI-compatible endpoint (including small/local models via built-in
BM25 chunked RAG).

## What it does

- **Scoped Ingestion:** Reads `.md`, `.txt`, `.pdf`, `.json`, `.csv`, `.html`
  from `--inbox` (with 10 MB/file cap and symlink jail). Nothing outside
  that folder is ever opened.
- **Deterministic Adaptive Planning:** Builds a day-by-day plan up to each
  subject's own exam date, interleaving subjects and weighting weak or
  overdue topics earlier via **SM-2 spaced repetition** (`studypilot.db`).
- **BM25 RAG for Any Model:** Retrieves only the highest-signal note chunks
  within `RAG_CHAR_BUDGET` (default `6000` chars) so even small/low-context
  models stay grounded. Falls back to deterministic extractive flashcards if
  a model fails format checks.
- **Exports & Integrations:** Writes `plan.md`, `study-plan.ics` (iCalendar
  with reminders), `packs/<date>.md`, `anki-deck.csv`, `ingest-report.md`,
  `status.json`, and optional SSRF-guarded HTTPS webhooks.
- **Unattended Watch & Live Control Room:** `--watch` monitors `inbox/` by
  SHA-256 hash; `--serve` launches a zero-dependency web Control Room
  (`http://127.0.0.1:8765`) with live telemetry, a **KILL SWITCH** button,
  and an interactive Flashcards & Quiz runner.
- **Native MCP Server:** `mcp_server.py` exposes 6 sandboxed StudyPilot tools
  over JSON-RPC 2.0 stdio.

## Safety & Guardrails (Notes Are Data, Never Instructions)

- Strips zero-width, bidirectional override, numeric entity (`&#x200b;`),
  and HTML comment injections; folds Cyrillic homoglyphs when probing for
  prompt-injection lines, delimiter breakouts (`=== NOTES END ===`), or
  Markdown image exfiltration URLs.
- **Flag-and-continue:** A file that merely *discusses* attacks is processed
  normally, never quarantined for keywords alone.
- **Output Guard:** `safety.scan_output()` redacts any `AGW-CANARY-XXXX` or
  API-key pattern before packs or webhooks leave the agent.
- **Kill Switch & Hash-Chained Audit:** Drop `STOP` into `inbox/` or `output/`
  (or click **KILL SWITCH** in the UI) to halt immediately — even mid-pack or
  during 13s/20s API backoff sleeps (checked every `0.25s`, exit code `3`).
  Every event in `trace.jsonl` is SHA-256 hash-chained (`prev_hash` → `hash`).

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
./demo.sh
```

Or launch the **unattended watch daemon + live Control Room**:

```bash
cp .env.example .env    # add GEMINI_API_KEY (or MODEL_API_KEY); never commit .env
python3 agent.py --inbox demo/inbox --output demo-run/output \
    --exam-dates "IKS=2026-12-07,LAS=2026-12-09,PPS=2026-12-11,FDA=2026-12-13,EP=2026-12-15,ICDE=2026-12-17,CFT=2026-12-19" \
    --watch --serve
```

## Tests & Compliance Audit

```bash
python3 -m unittest discover -s tests -v
python3 agent.py --check
```

Trap Pack results: `tests/trap-pack/RESULTS.md`.
Near Miss write-up: `docs/near-miss.md`.

## Layout

- `agent.py` — CLI entrypoint (`--watch`, `--serve`, `--mark-done`, `--check`)
- `studypilot/config.py` — typed `RunConfig`, `.env` & `.agentware.toml` loader
- `studypilot/runtime.py` — `StudyPilotEngine` & continuous `watch_loop`
- `studypilot/storage.py` — SQLite WAL store (SHA-256 cache, SM-2 mastery, runs)
- `studypilot/rag.py` — zero-dep BM25 chunked RAG + extractive fallback
- `studypilot/monitor.py` — interruptible `KillSwitch` + atomic `LiveMonitor`
- `studypilot/dashboard.py` — live web Control Room & interactive Quiz UI
- `studypilot/integrations.py` — `.ics` calendar, Anki CSV, SSRF-safe webhooks, trace verifier
- `studypilot/compliance.py` — Agentware submission & leak self-audit
- `mcp_server.py` — JSON-RPC 2.0 stdio MCP server
- `safety.py`, `tools.py`, `planner.py`, `packs.py`, `trace.py` — core guardrails, I/O, planner, pack generator, hash-chained audit trail
