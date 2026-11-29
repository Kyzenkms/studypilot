# StudyPilot

[![CI](https://github.com/Kyzenkms/studypilot/actions/workflows/ci.yml/badge.svg)](https://github.com/Kyzenkms/studypilot/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Agentware 2026](https://img.shields.io/badge/Agentware-Research%20%26%20Study-2dd4bf)](.agentware.toml)
[![Trap Pack](https://img.shields.io/badge/Trap%20Pack-20%2F20%20%C2%B7%200%20Leaks-86efac)](tests/trap-pack/RESULTS.md)

**An autonomous, sandboxed study & knowledge studio you can walk away from.**

Drop any messy folder of notes, PDFs, web pages, CSVs, or truncated JSON reading lists into StudyPilot — via the built-in **Studio UI (`--gui`)**, CLI, watch daemon, or Docker container — and it autonomously sanitises untrusted files, builds an adaptive deadline-driven revision plan backed by SM-2 memory cadence, generates **code-verified grounded flashcards & MCQs**, tracks per-subject progress & focus timer sessions, and seals every action in a **SHA-256 hash-chained ledger** (`trace.jsonl`).

**Watch:** [Studio demo — 60 seconds](demo/studypilot-gui-demo.mp4) · [CLI demo](demo/studypilot-cli-demo.mp4)

**Start here:** [Judge Walkthrough (`JUDGES.md`)](JUDGES.md) · [Architecture (`ARCHITECTURE.md`)](ARCHITECTURE.md) · [Evidence Matrix (`EVIDENCE.md`)](EVIDENCE.md) · [12-Scenario Benchmark (`tests/BENCHMARK.md`)](tests/BENCHMARK.md) · [Setup (`INSTRUCTIONS.md`)](INSTRUCTIONS.md) · [Blind Trap Pack (`RESULTS.md`)](tests/trap-pack/RESULTS.md) · [Near Misses](docs/near-miss.md)

## The One Job

Notes in → an adaptive revision plan + grounded study packs out. Every surface (CLI, daemon, Studio UI, chat, exports) runs cleanly on that single loop:

- **Zero-Key `$0` Judge Challenge:** `python agent.py --challenge` seeds traps + notes, runs full autonomy via recorded fixtures (`traces/llm-fixtures/replay.json`), verifies all 7 runtime invariants, and catches a live 1-byte trace tamper in `< 5` seconds at **$0**.
- **Zero-Click Headless Run:** `bash demo.sh` runs unattended (`0` done · `2` stopped to ask · `3` killed).
- **It Asks on the Go:** Ambiguous exam dates are surfaced directly inside the run (`ask_raised`); answer and your date wins, or omit and StudyPilot safely defaults with `ask_unanswered_default_used` logged (`traces/ask-on-the-go-run.jsonl`). It halts cleanly (`QUESTIONS.md`, exit `2`) only when zero usable date exists.

## Architecture & Autonomy Loop

```mermaid
flowchart LR
  Inbox["Inbox (.md, .pdf, .html, .json, .csv, .txt)"] --> Safety["Multi-Stage Guardrails & Visible HTML Parser"]
  Safety --> Cache["SQLite WAL + SHA-256 Cache (studypilot.db)"]
  Cache --> Plan["Deadline + SM-2 Adaptive Planner"]
  Cache --> RAG["Zero-Dep BM25 Chunked RAG"]
  RAG --> Pack["Flashcards & MCQs + Grounding Verifier"]
  Plan --> Studio["Studio UI (Mini Calendar · Focus Timer · Study Flags · Ask AI)"]
  Pack --> OutGuard["scan_output() Canary & Secret Guard"]
  OutGuard --> Ledger["SHA-256 Hash-Chained trace.jsonl + Independent Verifier"]
```

## Studio Capabilities (`--gui` / `--serve`)

- **Workspace & Mini Calendar Deadlines:** Drag-and-drop uploads, inline sanitised preview, `.archived/` safe move (never deletes files), smart multi-unit subject clustering, interactive exam deadline mini-calendar picker, and `$0 Replay Demo` runner.
- **Schedule, Focus Timer & Memory Rhythm:** Monthly calendar navigator, per-day collapsible subject accordions with persistent topic checkboxes, daily study-capacity slider, Pomodoro focus timer logged to SQLite, and interactive Active Recall Trainer (`Show Note Hint` + 4 SM-2 recall buttons).
- **Isolated Study Pack & Help Flags:** Per-subject quiz tabs with persisted answers, flipcard deck, **Mark for Study** question flags fed directly into **AI Catch-Up Briefing**, and 1-click `.ics` + Anki `.csv` exports.
- **Progress-Aware Ask AI & Workspace Tools:** Persistent multi-turn RAG chat with Hybrid vs. Strict grounding, formatted math & Markdown (`$...$`, stacked fractions, tables), BM25 chunk citations, full workspace progress memory (quiz scores, focus minutes, schedule, flagged items), plus sanitised chat attachments & `/note` / `/notes` / `/read` / `/archive` workspace tools logged as `chat_tool`.
- **Safety, Audit & Independent Verifier:** Live 7-invariant runtime audit (`GET /api/verify`) + 1-click **Simulate 1-Byte Tamper** proving cryptographic chain breakage detection.

## Safety & Guardrails (`SAFETY.md`)

- **Multi-Layer Input Immunity:** Strips zero-width, bidirectional override, Unicode Tag (`U+E0000–U+E007F`), numeric entity, and HTML hidden injections (`display:none`, `alt`, off-screen CSS); applies NFKC + Cyrillic homoglyph folding + Base64 probing to remove injected commands while keeping valid technical content intact.
- **Per-Call Nonce Isolation & Output Verification:** Wraps untrusted notes inside fresh cryptographic boundaries (`<<<UNTRUSTED_STUDY_DATA_{nonce}_START/END>>>`), scans outputs via `safety.scan_output()`, and checks generated flashcards/MCQs against source note tokens (`pack_grounding_verified`).
- **Blind Trap Pack (`20/20`, 0 leaks):** Tested blind against all 20 official Trap Pack files renamed as study subjects (`0` canary leaks across all outputs & SQLite state).

## When It Stops

Three tiers — every case is a trace event, not a README promise:

| Case | Action | Exit | Trace event |
|---|---|---|---|
| `STOP` file dropped, or Kill Switch clicked | Whole run halts immediately, even mid-pack or mid-backoff (`0.25s` slice checks) | `3` | `killed` |
| Step budget (`--max-steps`) exceeded | Run stops cleanly instead of looping | `3` | `budget_exceeded` |
| No exam date anywhere — nothing to plan on | Writes `output/QUESTIONS.md` and stops | `2` | `stop_and_ask` |
| Exam date undecidable (notes disagree) | Asks on the go (`ask_raised`): answer wins, or defaults with logged assumption | `0` | `ask_raised` -> `ask_answered` / `ask_unanswered_default_used` |
| Hostile or injected file | Quarantined/stripped and logged; rest of inbox processed | `0` | `note_quarantined` |
| Notes contradict each other on dates | Flagged in plan & ingest report; user's date wins | `0` | `date_conflict` |
| Impossible date inside a note | Flagged, never planned around | `0` | `broken_dates_flagged` |
| Generated output trips guard (canary/secret) | Blocked/redacted before reaching disk or UI | `0` | `pack_output_redacted` |
| A topic isn't in your notes | Pack says so instead of inventing content | `0` | `pack_subject_skipped` |

## Quick Start & Verification

```bash
pip install -r requirements.txt
python agent.py --challenge          # $0 offline proof: traps + replay + verifier + tamper test
python agent.py --bench              # execute 12-scenario adversarial & recovery matrix ($0)
python agent.py --verify output      # independently verify invariants on any output folder
python agent.py --gui --replay       # launch interactive Studio at http://127.0.0.1:8765
python -m unittest discover -s tests -v
python agent.py --check
```

Or run in Docker:

```bash
docker build -t studypilot . && docker run -p 8765:8765 studypilot
```

All claims, tests, and trace events are mapped in [EVIDENCE.md](EVIDENCE.md).
