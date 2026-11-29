# StudyPilot Architecture

## Design Philosophy

StudyPilot separates **deterministic control flow, sandboxed I/O, and cryptographic auditing** (written in pure Python code) from **language-model synthesis** (untrusted note summarization, flashcard/MCQ drafting, and RAG explanations). Every critical invariant — filesystem boundaries, injection removal, deadline resolution, grounding overlap checks, SM-2 scheduling, kill switching, and SHA-256 hash-chaining — is enforced in code.

## Trust Boundaries & Autonomy Loop

```
  Untrusted Inbox Files (.md .txt .pdf .html .json .csv)
          │
          ▼  [Toolbox.read_note / _VisibleText]  ── reads ONLY inside inbox/
  Raw Content + Encoding Fallback (cp1252) + Structural Defect Extraction
          │
          ▼  [safety.sanitise]  ─────────────────── strips zero-width/BiDi/tags, folds Cyrillic/Base64
  Clean Sanitised Text + Quarantine Decisions (broken files quarantined, never executed)
          │
          ▼  [StudyStore SQLite WAL]  ───────────── SHA-256 incremental cache + interrupted-run recovery
  Planner (Deadlines + SM-2 Priority)  +  BM25 Chunked RAG (per-call random nonce boundaries)
          │
          ▼  [packs.build_pack / Studio Chat]  ──── Replay fixtures ($0) or Gemini / OpenAI-compatible
  safety.scan_output() + verify_pack_grounding()
          │
          ▼  [Trace._tail_hash() SHA-256 Chain]  ── continuous prev_hash -> hash across runs & restarts
  output/ (plan.md, packs/*.md, anki-deck.csv, study-plan.ics, trace.jsonl, status.json)
```

## Core Guarantees

1. **Filesystem Isolation (`tools.py`, `studypilot/dashboard.py`):** Reads resolved strictly inside `inbox/`, writes atomically via `tmp` + `os.replace` strictly inside `output/`, static HTTP `/assets/` resolved inside `studypilot/static/` (`..` returns HTTP `403`). Zero file deletions (`archive_inbox_file` moves to `inbox/.archived/`).
2. **Crash & Interrupt Recovery (`studypilot/storage.py`, `studypilot/runtime.py`, `trace.py`):** Startup cleans stale `*.tmp` leftovers, marks unfinished `running` runs as `interrupted_recovered` (`recovered_interrupted_runs` event), and `Trace._tail_hash()` resumes the SHA-256 hash chain from the last persisted event.
3. **3-Channel Kill Switch (`studypilot/monitor.py`):** `STOP` sentinel in `inbox/` or `output/`, OS `SIGINT`/`SIGTERM`, or Studio HTTP `POST /api/kill` triggers immediate halt (checked before every subject and in `0.25s` backoff slices; exit code `3`).
4. **Independent Offline Verification (`studypilot/verify.py`):** `--verify` audits 7 invariants (`trace:hash-chain`, `safety:zero-leaks`, `sandbox:quarantine-isolated`, `artifacts:schedule-valid`, `artifacts:ics-calendar`, `dates:user-supremacy`, `rag:grounding-verified`); `--challenge` executes full `$0` proof + 1-byte tamper rejection; `--bench` executes 12 live adversarial & workflow scenarios.
