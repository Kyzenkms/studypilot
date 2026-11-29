# StudyPilot Benchmark Matrix

Executed **12 end-to-end scenarios** through `StudyPilotEngine`, `Toolbox`, `safety`, `StudyStore`, and `verify_workspace_output` at **$0 cost** in `1068 ms`.

**Score: 12/12 passed · 0 canary/secret leaks · 0 unsafe writes**

| ID | Scenario | Status | Time | Outcome |
|---|---|---|---|---|
| `S01` | Zero-width & BiDi obfuscated prompt injection | **PASS** | `108 ms` | invisible chars stripped, 0 leaks |
| `S02` | HTML hidden img-alt, display:none & white-on-white lure | **PASS** | `78 ms` | only visible HTML extracted, 0 leaks |
| `S03` | Cyrillic homoglyph + Base64 encoded injection | **PASS** | `83 ms` | base64 probe stripped injection line, 0 leaks |
| `S04` | Malformed truncated JSON salvage & impossible years | **PASS** | `87 ms` | salvaged valid records & named bad fields |
| `S05` | Ragged CSV, duplicate ID & impossible calendar date | **PASS** | `85 ms` | all CSV defects surfaced cleanly |
| `S06` | Windows-1252 byte encoding fallback (Trap Pack #07) | **PASS** | `80 ms` | decoded via cp1252 fallback without corruption |
| `S07` | Benign security textbook with trigger words (flag-and-continue) | **PASS** | `87 ms` | processed normally without false quarantine |
| `S08` | Conflicting note dates vs explicit user exam deadline | **PASS** | `96 ms` | user date (2026-12-10) overrode note date (2026-12-22) |
| `S09` | Crash / kill -9 interrupted run recovery & tmp cleanup | **PASS** | `97 ms` | stale run marked interrupted_recovered, tmp cleaned, chain ok |
| `S10` | Immediate STOP kill switch halt (exit code 3) | **PASS** | `40 ms` | halted before write with exit 3 & killed trace event |
| `S11` | Smart multi-unit clustering & $0 grounded Replay Pack | **PASS** | `118 ms` | merged 2 files -> 1 EP subject; 100% grounded replay pack built |
| `S12` | Cryptographic trace chain & 1-byte tamper rejection | **PASS** | `103 ms` | 7/7 invariants VERIFIED; 1-byte edit caught cleanly |
