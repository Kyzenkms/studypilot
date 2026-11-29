# AGENT.md - StudyPilot

## What it is

A layered, unattended revision agent. Input: a folder of study notes and
the student's exam date(s). Output: an adaptive day-by-day revision plan
(with SM-2 spaced-repetition priority), a daily flashcard + quiz pack
grounded in those notes, an ingest report, a live status heartbeat
(`output/status.json`), a SQLite mastery/cache store (`output/studypilot.db`),
and a full JSONL audit trace. When material is missing, broken or
contradictory it stops and asks (`output/QUESTIONS.md`, exit code 2).

## Models

Default: Google Gemini - the primary model comes from `GEMINI_MODEL`
(default `gemini-2.5-flash`), with automatic fallback across Gemini
Flash models when one hits its quota. Any OpenAI-compatible endpoint
can be configured instead (base URL + key in `.env` or the Studio
settings). With no key at all the agent still runs end-to-end: plans,
reports, the audit trace and exports are built locally, and packs
fall back to extractive topic lists.

## Architecture layers

- `agent.py` - CLI entrypoint (`--watch`, `--serve`, `--mark-done`, `--force`, `--no-pack`)
- `studypilot/config.py` - typed `RunConfig`, `.env` / `.agentware.toml` loading, secret collection
- `studypilot/runtime.py` - `StudyPilotEngine` + continuous `watch_loop` daemon
- `studypilot/storage.py` - SQLite WAL store (`studypilot.db`): SHA-256 incremental cache, SM-2 spaced repetition, run history
- `studypilot/monitor.py` - interruptible `KillSwitch` (0.25s sleep slicing) + atomic `LiveMonitor` (`status.json`)
- `studypilot/dashboard.py` - zero-dependency live web Control Room, Kill Switch UI & Interactive Quiz runner
- `safety.py` - multi-stage input sanitiser (zero-width/bidi, HTML comments, injection lines, dates) + `scan_output()` canary/secret guard
- `tools.py` - scoped inbox/output I/O + interruptible model client
- `planner.py` - deterministic adaptive scheduler (per-subject deadlines + SM-2 priority weights)
- `packs.py` - grounded flashcard + MCQ generator + quiz markdown parser
- `trace.py` - JSONL audit trail with automatic secret redaction

## Autonomy loop

1. List the inbox (scoped read - nothing outside it is ever opened).
2. Check SHA-256 digest in `studypilot.db` (skip unchanged files unless `--force`).
3. Read and sanitise each file; quarantine the unusable, flag the broken.
4. Resolve exam dates: the user's word first, per-subject dates supported; note dates are evidence, never orders.
5. Build the plan deterministically, weighted by SM-2 mastery priorities.
6. Generate today's pack with the model, checking `KillSwitch` before every subject and every 0.25s during API pacing, and scanning output with `safety.scan_output()`.
7. Record progress & run metrics; on `--mark-done` or quiz submission, update SM-2 intervals and reshuffle remaining topics.

## Kill switch and live monitoring

- Dropping a file named `STOP` into `inbox/` or `output/` (or clicking **KILL SWITCH** in `--serve` mode) halts the run immediately — including mid-pack and during 13s/20s API backoff sleeps (exit code 3, `killed` event in `trace.jsonl`).
- `output/status.json` is atomically updated at every phase and step for live monitoring.
- `--max-steps` (default 200) caps one run's work.

## Exit codes

- `0` - plan (and pack, when a model key is configured) written
- `2` - stopped to ask; see `output/QUESTIONS.md`
- `3` - halted by the STOP kill switch or step budget
