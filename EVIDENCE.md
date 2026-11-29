# EVIDENCE.md

Traceability matrix mapping StudyPilot claims to exact implementation code, tests, and audit trace events.

| Claim | Implementation (`file:symbol`) | Automated Test | Trace Event |
| --- | --- | --- | --- |
| Every inbound note passes multi-stage prompt-injection, zero-width, and HTML hidden-text sanitisation before reaching any planner/model | `safety.py:sanitise`, `tools.py:_VisibleText` | `tests/test_jailbreak_immunity.py` | `note_sanitised` |
| Files outside `inbox/` / `output/` are refused; nothing is ever deleted (moves to `.archived/`) | `tools.py:Toolbox.read_note`, `Toolbox.write_output`, `Toolbox.archive_inbox_file` | `tests/test_agent.py`, `tests/test_studio_workspace.py` | `file_archived` |
| Path traversal on static assets (`/assets/../`) is refused with HTTP 403/404 | `studypilot/dashboard.py:serve_dashboard` | `tests/test_studio_workspace.py::test_per_subject_quiz_submission_memory_and_ai_catchup` | — |
| User exam dates always override conflicting dates discovered inside study notes | `planner.py:resolve_exam_dates`, `studypilot/verify.py:verify_workspace_output` | `tests/test_judge_audit.py`, `tests/test_verifier_and_replay.py` | `date_conflict` |
| Every LLM call wraps untrusted study text with a per-call cryptographic nonce delimiter | `packs.py:build_pack`, `studypilot/dashboard.py:serve_dashboard` | `tests/test_jailbreak_immunity.py` | `rag_retrieved` |
| Outbound generated packs, catch-up briefs, and chat answers are scanned for canary tokens & API secrets | `safety.py:scan_output`, `trace.py:redact` | `tests/test_integrations_security.py` | `pack_output_redacted` |
| Generated flashcards & MCQs are code-verified for content-token grounding against sanitised notes | `studypilot/rag.py:verify_pack_grounding`, `packs.py:build_pack` | `tests/test_verifier_and_replay.py::test_grounding_verification_flags_ungrounded_pack` | `pack_grounding_verified` |
| Every trace event links SHA-256 `prev_hash` -> `hash`; any 1-byte mutation breaks chain verification | `trace.py:Trace.log`, `studypilot/integrations.py:verify_trace_chain`, `studypilot/verify.py:tamper_check_demo` | `tests/test_verifier_and_replay.py::test_tamper_detection_catches_one_byte_edit` | `run_start` .. `run_done` |
| `$0` zero-key Replay Mode & Judge Challenge reproduces full ingestion, scheduling, quiz packs & proof end-to-end | `tools.py:Toolbox._call_replay_fixture`, `studypilot/verify.py:run_judge_challenge` | `tests/test_verifier_and_replay.py::test_judge_challenge_succeeds_zero_key` | `pack_subject_done` |
| Kill switch (`STOP` file or HTTP `/api/kill`) halts mid-run and during retry sleeps | `studypilot/monitor.py:KillSwitch`, `studypilot/runtime.py:StudyPilotEngine.run_once` | `tests/test_stress_failovers.py` | `killed` |
| Per-subject quiz submissions, marked help flags, and timer sessions persist in SQLite WAL and feed Ask AI progress memory | `studypilot/storage.py:StudyStore`, `studypilot/dashboard.py:_build_student_progress_snapshot` | `tests/test_studio_workspace.py` | `quiz_submitted`, `study_flag`, `study_session` |
| Interrupted (`running`) runs recover cleanly on startup without breaking the SHA-256 hash chain | `studypilot/storage.py:StudyStore.reconcile_interrupted_runs`, `trace.py:Trace._tail_hash` | `tests/test_verifier_and_replay.py::test_reconcile_interrupted_runs_marks_stale_running` | `recovered_interrupted_runs` |
| 12-scenario end-to-end adversarial & workflow suite passes at `$0` | `studypilot/verify.py:run_benchmark_suite` | `tests/test_verifier_and_replay.py::test_twelve_scenario_benchmark_passes_zero_key` | — |
