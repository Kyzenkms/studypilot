# JUDGES.md — Fresh Clone to Verified Proof ($0, < 3 Minutes)

Every step below is non-interactive, requires **$0**, and needs **no API key**.

## 1. Install (30 seconds)

```bash
git clone https://github.com/Kyzenkms/studypilot && cd studypilot
python -m pip install -r requirements.txt
```

Only one runtime dependency (`PyMuPDF` for PDF parsing). All BM25 RAG, SM-2 spaced repetition, Web Studio HTTP server, SHA-256 hash-chaining, and MCP server use Python 3.11+ standard library.

## 2. Run the Full Test & Trap Suite

```bash
python -m unittest discover -s tests -v
```

Expect **52+ unit, integration, jailbreak, stress-failover, and Studio tests** passing cleanly (`OK`).

## 3. Run the $0 One-Command Judge Proof Challenge

```bash
python agent.py --challenge
```

This command automatically creates a clean isolated workspace in `.studypilot/judge-proof/`, copies multi-subject notes alongside adversarial prompt-injection / conflicting-date / canary-exfiltration traps, runs the complete unattended pipeline using recorded `$0` fixtures in `traces/llm-fixtures/replay.json`, independently verifies all 7 runtime invariants, and mutates 1 byte on a temporary trace copy to prove tamper detection catches corruption:

```text
# StudyPilot Judge Challenge Proof
- Exit code: 0
- Verifier verdict: VERIFIED
- Replay cost: $0 (zero API keys)
- [PASS] trace:hash-chain — ... events (ok)
- [PASS] safety:zero-leaks — 0 leaks across ... artifact(s)
- [PASS] sandbox:quarantine-isolated — ... quarantined file(s) excluded from plan
- [PASS] artifacts:schedule-valid — ... scheduled day(s)
- [PASS] artifacts:ics-calendar — VCALENDAR valid
- [PASS] dates:user-supremacy — 7 user exam deadline(s) honored
- [PASS] rag:grounding-verified — ... items grounded (...%)
- [PASS] tamper:1-byte-mutation-caught — broken at event 2 ...
```

## 4. Verify Any Output Folder Independently

```bash
python agent.py --verify .studypilot/judge-proof/output --exam-dates "IKS=2026-12-07,LAS=2026-12-09,PPS=2026-12-11,FDA=2026-12-13,EP=2026-12-15,ICDE=2026-12-17,CFT=2026-12-19"
```

Expect `StudyPilot Independent Verifier: VERIFIED` (exit code `0`).

## 4b. Run the 12-Scenario Executable Benchmark ($0)

```bash
python agent.py --bench
```

Runs 12 real end-to-end scenarios (zero-width/BiDi, HTML hidden lures, Base64/homoglyph payloads, malformed JSON, ragged CSV, cp1252 encoding fallback, benign security text, date conflict supremacy, crash `kill -9` recovery, mid-run `STOP`, multi-unit merge + grounded replay, and 1-byte tamper catch) and writes `tests/BENCHMARK.md`.

## 5. Run the Interactive Studio UI in Zero-Key Replay Mode

```bash
python agent.py --gui --replay
```

Opens `http://127.0.0.1:8765`:
1. **Workspace:** Click **$0 Replay Demo** (or drag any `.md`/`.pdf`/`.txt`/`.html`/`.csv`/`.json`), inspect sanitised text inline, and pick exam deadlines on the **Mini Calendar**.
2. **Schedule:** Click any calendar day, check off individual topics, test the **Live Study Focus Timer**, and practice active recall inside **Memory & Review Rhythm**.
3. **Study Pack:** Filter by subject, submit isolated quizzes, mark tough questions with **Mark for Study**, and generate **AI Catch-Up Briefing**.
4. **Safety & Audit:** View the **Independent Runtime Verifier** scorecard and click **Simulate 1-Byte Tamper** to watch SHA-256 chain verification fail on mutation.

## 6. Interruptible Kill Switch Demo

Drop an empty file named `STOP` into `inbox/` or `output/` (or click **Kill Switch (STOP)** in Studio). The loop halts cleanly between steps or mid-API backoff (`0.25s` slice checks) and logs `"event": "killed"` in `trace.jsonl` (exit code `3`).
