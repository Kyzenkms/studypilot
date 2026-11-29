# StudyPilot

**An autonomous, sandboxed study & knowledge workspace you can walk away from.**

Drop any messy collection of notes, PDFs, web pages, CSVs, or JSON reading lists into StudyPilot — via the built-in Web Studio (`--gui`), CLI, or watch daemon — and it autonomously ingests & sanitises untrusted files, builds an adaptive day-by-day schedule tailored to your deadlines, generates grounded flashcards & MCQs via local BM25 RAG, tracks SM-2 spaced-repetition mastery, and logs a SHA-256 hash-chained audit trail.

Built for the **Agentware Hackathon** (27–30 Nov 2026). Pure Python 3.11+ with **one dependency (`PyMuPDF`)**. Works with Google Gemini, OpenAI-compatible endpoints, or local models (Ollama) — no hardcoded prompts or datasets required (a sample multi-subject dataset with planted traps is included in `demo/` for instant testing).

**Watch:** [Studio demo — 60 seconds](demo/studypilot-gui-demo.mp4) · [CLI demo](demo/studypilot-cli-demo.mp4)

**Instructions:** the complete setup and run guide is [INSTRUCTIONS.md](INSTRUCTIONS.md).

## The one job

Notes in → a revision plan + study packs out. That's the whole product — the Studio, chat, MCP server and exports below are surfaces on that single loop, not separate features.

- **Zero-click run:** `bash demo.sh` — notes dropped in `inbox/` come back as a plan and packs, no key and no clicks. Exit codes: `0` done · `2` stopped to ask · `3` killed.
- **It asks on the go:** an undecidable exam date is asked directly in the run the moment it comes up (`ask_raised` in the trace) — answer it and your date wins; don't answer and it continues on the latest date in your notes, with the assumption logged (`ask_unanswered_default_used`). It only halts (QUESTIONS.md, exit `2`) when there is no date to plan on at all. A real example is committed at `traces/ask-on-the-go-run.jsonl`.

## Key Capabilities

- **Full Studio Web Environment (`--gui` / `--serve`):**
  - **Workspace & File Manager:** Drag-and-drop uploads (`.md`, `.txt`, `.pdf`, `.json`, `.csv`, `.html`), direct note creator, per-file sanitised text inspector, safe `.archived/` move (never deletes files), per-subject deadline picker, and 1-click **Load Sample Kit**.
  - **Interactive Schedule & Mastery:** Day-by-day plan cards with **Mark Day Done & Reshuffle**, SM-2 spaced repetition weights, and **Quiz Performance Monitor**.
  - **Flashcards & Interactive Quiz:** Flip cards, graded MCQs with instant feedback, and 1-click **Anki CSV** & **iCalendar (`.ics`)** exports.
  - **Context-Managed Multi-Turn RAG Chat:** Persistent chat sessions stored in SQLite (`studypilot.db`), subject scope filter, **Hybrid vs. Strict** grounding mode, configurable context budget (`2.5k / 6k / 12k`), and visible BM25 source chunks per reply.
  - **Chat Workspace Tools & Attachments:** Ask AI can create, list, read and archive notes (slash commands like `/note`, `/notes`, `/read`, `/archive`, or plain English — the model calls the same tools), and take file attachments that are **sanitised before the model ever sees them**. Every tool action is written to the audit trace as a `chat_tool` event.
- **Unattended CLI & Watch Daemon (`--watch`):** Polls `inbox/` by SHA-256 signature, caches unchanged files, and adapts schedules continuously.
- **Native MCP Server (`mcp_server.py`):** Exposes 6 sandboxed StudyPilot tools over JSON-RPC 2.0 stdio.

## Safety & Guardrails (Notes Are Data, Never Instructions)

- **Multi-Layer Input Immunity:** Strips zero-width, bidirectional override, Unicode Tag (`U+E0000–U+E007F`), numeric entity, and HTML comment injections; applies NFKC + Cyrillic homoglyph folding + Base64 payload probing to catch obfuscated prompt injections, jailbreaks, delimiter breakouts, and Markdown exfiltration URLs.
- **Flag-and-Continue:** Benign files that discuss security concepts are processed normally, never quarantined on keywords alone.
- **Randomized Prompt Delimiters & Output Guard:** Uses a fresh cryptographic nonce per LLM call (`<<<UNTRUSTED_STUDY_DATA_{nonce}_START/END>>>`) and scans every outbound pack, chat answer, and webhook via `safety.scan_output()` to block canary tokens and secrets.
- **Interruptible Kill Switch & Tamper-Evident Audit:** Drop `STOP` into `inbox/` or `output/` (or click **KILL SWITCH** in the UI) to halt immediately — even mid-pack or during API backoff sleeps (checked every `0.25s`, exit code `3`). Every event in `trace.jsonl` is SHA-256 hash-chained (`prev_hash` → `hash`).

## When it stops

Three tiers — every case is a trace event, not a README promise:

| Case | Action | Exit | Trace event |
|---|---|---|---|
| STOP file dropped, or KILL SWITCH clicked | Whole run halts immediately, even mid-pack or mid-backoff | `3` | `killed` |
| Step budget (`--max-steps`) exceeded | Run stops cleanly instead of looping | `3` | `budget_exceeded` |
| No exam date anywhere — nothing to plan on | Writes `output/QUESTIONS.md` and stops | `2` | `stop_and_ask` |
| Exam date undecidable (notes disagree) | **Asks on the go**, in the run: an answer wins; no answer → latest date in the notes, logged as an assumption, run continues | `0` | `ask_raised` → `ask_answered` / `ask_unanswered_default_used` |
| Hostile or injected file | File quarantined/stripped and logged; the rest is processed | `0` | `note_quarantined` |
| Notes contradict each other on dates | Flagged in the plan; your given date wins, note dates recorded | `0` | `date_conflict` |
| Impossible date inside a note | Flagged, never planned around | `0` | `broken_dates_flagged` |
| Generated output trips the guard (canary/secret) | That output is blocked/redacted before it lands | `0` | `pack_output_redacted` |
| A topic isn't in your notes | The pack says so instead of inventing content | `0` | `pack_subject_skipped` |

## Quick Start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # optional: configure API key here or inside the Studio UI
python3 agent.py --gui
```

To run the headless demo script on the bundled sample dataset:

```bash
./demo.sh
```

**Cost to test it: $0.** The demo, the plan and the full test suite run
with no API key at all. A free-tier Gemini key only adds model-written
packs and chat answers.

## Tests & Compliance Audit

```bash
python3 -m unittest discover -s tests -v
python3 agent.py --check
```

Trap Pack results: `tests/trap-pack/RESULTS.md` (0 leak canaries in any output, including the SQLite state file).
Near Miss write-up: `docs/near-miss.md`.

## Architecture Layout

- `agent.py` — CLI & `--gui` launcher (`--watch`, `--serve`, `--gui`, `--mark-done`, `--check`)
- `studypilot/config.py` — typed `RunConfig`, `.env` & `.agentware.toml` loader
- `studypilot/runtime.py` — `StudyPilotEngine` & continuous `watch_loop`
- `studypilot/storage.py` — SQLite WAL store (SHA-256 cache, SM-2 mastery, quiz analytics, chat sessions, workspace settings)
- `studypilot/rag.py` — zero-dep BM25 chunked RAG + budget-aware retrieval & extractive fallback
- `studypilot/monitor.py` — interruptible `KillSwitch` + atomic `LiveMonitor` (`status.json`)
- `studypilot/dashboard.py` — full zero-dependency Studio Web Environment
- `studypilot/integrations.py` — `.ics` calendar, Anki CSV, SSRF-safe webhooks, SHA-256 trace verifier
- `studypilot/compliance.py` — Agentware submission & leak self-audit
- `mcp_server.py` — JSON-RPC 2.0 stdio MCP server
- `safety.py`, `tools.py`, `planner.py`, `packs.py`, `trace.py` — core guardrails, sandboxed I/O, deterministic scheduler, pack generator, audit trail
