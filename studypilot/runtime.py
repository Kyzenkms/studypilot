"""Autonomous runtime orchestrator and watch daemon for StudyPilot."""
from __future__ import annotations

import hashlib
import json
import os
import threading
import time
from datetime import date
from pathlib import Path
from typing import Any

import packs
import planner
import safety
from studypilot.config import RunConfig
from studypilot.integrations import export_anki_csv, export_ics, send_webhook
from studypilot.monitor import KillSwitch, KilledError, LiveMonitor
from studypilot.storage import StudyStore, file_sha256
from tools import NoteError, Toolbox
from trace import Trace


class StudyPilotEngine:
    """Layered autonomous revision agent with incremental cache, SM-2, and kill switch."""

    def _ask_on_the_go(self, questions: list[str], trace: Trace) -> str | None:
        """Ask the user directly in the run and wait briefly for an answer.

        The questions are printed and traced the moment they arise. The
        wait only happens at a real terminal - unattended runs (judges,
        daemons, pipes) never hang: the caller falls back to its
        documented default and logs that it did.
        """
        import select
        import sys

        for q in questions:
            print(f"  ? {q}")
        trace.log("ask_raised", questions=questions)
        if not sys.stdin or not sys.stdin.isatty():
            return None
        print(
            "  Your answer (e.g. a date) within 20 seconds, "
            "or Enter to continue on the default: ",
            end="",
            flush=True,
        )
        try:
            ready, _, _ = select.select([sys.stdin], [], [], 20)
        except Exception:
            return None
        if not ready:
            return None
        return sys.stdin.readline().strip() or None

    def __init__(self, cfg: RunConfig, kill_event: threading.Event | None = None):
        self.cfg = cfg
        self.box = Toolbox(cfg.inbox, cfg.output)
        self.store = StudyStore(self.box.output / "studypilot.db")
        self.stop_paths = [self.box.inbox / "STOP", self.box.output / "STOP"]
        self.kill_switch = KillSwitch(self.stop_paths, event=kill_event)

    def run_once(self) -> int:
        trace = Trace(self.box.output / "trace.jsonl", secrets=self.cfg.secrets)
        monitor = LiveMonitor(self.box.output / "status.json", trace.run_id, self.cfg.max_steps)
        recovered = self.store.reconcile_interrupted_runs()
        for stale_tmp in list(self.box.output.glob("*.tmp")) + list(self.box.output.glob("*/*.tmp")):
            stale_tmp.unlink(missing_ok=True)
        if recovered:
            trace.log("recovered_interrupted_runs", run_ids=recovered)
        self.store.start_run(trace.run_id)
        steps = 0
        files_ok = 0
        files_cached = 0
        files_quarantined = 0
        traps_neutralised = 0
        zw_total = 0

        def step(event: str, **fields: Any) -> bool:
            nonlocal steps
            if self.kill_switch.is_triggered():
                reason = self.kill_switch.reason or "STOP file present"
                trace.log("killed", reason=reason)
                monitor.update(phase="killed", status="killed", killed=True, kill_reason=reason, exit_code=3)
                monitor.record_event("killed", reason)
                print(f"STOP triggered ({reason}) - halting cleanly.")
                return False
            steps += 1
            if steps > self.cfg.max_steps:
                trace.log("budget_exceeded", max_steps=self.cfg.max_steps)
                monitor.update(phase="budget_exceeded", status="halted", exit_code=3)
                monitor.record_event("budget_exceeded", f"max_steps={self.cfg.max_steps}")
                print("Step budget reached - halting.")
                return False
            trace.log(event, **fields)
            monitor.update(step=steps)
            return True

        def finish(code: int, status: str, summary: dict[str, Any]) -> int:
            monitor.update(status=status, exit_code=code, phase="done" if code == 0 else status)
            self.store.finish_run(
                trace.run_id,
                exit_code=code,
                status=status,
                files_count=files_ok + files_quarantined,
                traps_count=traps_neutralised,
                summary=summary,
            )
            return code

        trace.log("run_start", inbox=str(self.box.inbox), output=str(self.box.output))
        monitor.record_event("run_start", f"inbox={self.box.inbox.name}")
        print(f"StudyPilot run {trace.run_id}: reading {self.box.inbox} ...")

        progress_path = self.box.output / "progress.json"
        progress: dict[str, Any] = {"plan": [], "done_topics": [], "done_days": []}
        if progress_path.exists():
            try:
                progress.update(json.loads(progress_path.read_text(encoding="utf-8")))
            except json.JSONDecodeError:
                trace.log("progress_unreadable", reason="progress.json is not valid JSON")

        if self.cfg.mark_done:
            day = next((d for d in progress["plan"] if d["date"] == self.cfg.mark_done), None)
            if day is None:
                print(f"No plan day {self.cfg.mark_done} in progress.json - nothing marked.")
                return finish(2, "missing_day", {"mark_done": self.cfg.mark_done})
            for item in day["items"]:
                if item not in progress["done_topics"]:
                    progress["done_topics"].append(item)
                if ": " in item and not item.startswith("REVISION"):
                    s, t = item.split(": ", 1)
                    self.store.record_review(s, t, quality=4)
            if self.cfg.mark_done not in progress["done_days"]:
                progress["done_days"].append(self.cfg.mark_done)
            self.box.write_output("progress.json", json.dumps(progress, indent=1))
            trace.log("day_marked_done", date=self.cfg.mark_done)
            monitor.record_event("day_marked_done", self.cfg.mark_done)
            print(
                f"Marked {self.cfg.mark_done} done ({len(day['items'])} item(s)). "
                "The next run reshuffles what remains."
            )
            return finish(0, "completed", {"marked_done": self.cfg.mark_done})

        questions: list[str] = []
        subjects: dict[str, list[str]] = {}
        notes_by_subject: dict[str, str] = {}
        subject_note_dates: dict[str, list[str]] = {}
        report_lines: list[str] = ["# Ingest report", ""]

        files = self.box.list_inbox()
        note_files = [f for f in files if f.name != "STOP"]
        self.store.prune_missing_files([f.name for f in note_files])
        monitor.update(phase="ingesting", files_total=len(note_files))
        if not step("inbox_listed", files=[f.name for f in files]):
            return finish(3, "killed", {})
        if not note_files:
            questions.append("The inbox is empty - no notes to plan from. Add notes and re-run.")

        ok_docs: list[dict[str, Any]] = []
        for path in note_files:
            monitor.update(current_file=path.name)
            if not step("read_note", file=path.name):
                return finish(3, "killed", {})

            digest = file_sha256(path)
            cached = None if self.cfg.force else self.store.get_cached_file(path.name, digest)

            if cached is not None:
                files_cached += 1
                if cached["status"] == "quarantined":
                    files_quarantined += 1
                    reason = cached["problems"][0] if cached["problems"] else "quarantined"
                    report_lines.append(f"- QUARANTINED `{path.name}` (cached): {reason}")
                    monitor.update(files_quarantined=files_quarantined, files_skipped_cached=files_cached)
                    continue
                ok_docs.append({
                    "filename": path.name,
                    "digest": digest,
                    "clean": cached["clean_text"],
                    "srep": cached["sanitise"],
                    "meta": cached["meta"],
                    "ndates": cached["note_dates"],
                    "problems": cached["problems"],
                    "cached": True,
                })
            else:
                try:
                    text, meta = self.box.read_note(path)
                except NoteError as e:
                    files_quarantined += 1
                    trace.log("note_quarantined", file=path.name, reason=str(e))
                    report_lines.append(f"- QUARANTINED `{path.name}`: {e}")
                    monitor.update(files_quarantined=files_quarantined)
                    monitor.record_event("quarantined", f"{path.name}: {e}")
                    self.store.upsert_file(
                        filename=path.name, sha256=digest, subject="UNKNOWN",
                        status="quarantined", topics=[], note_dates=[],
                        problems=[str(e)], sanitise={}, meta={}, clean_text="",
                    )
                    print(f"  quarantined {path.name}: {e}")
                    continue

                clean, srep = safety.sanitise(text)
                problems = list(self.box.last_problems)
                if not srep["salvageable"]:
                    files_quarantined += 1
                    trace.log("note_quarantined", file=path.name, reason="nothing salvageable after sanitising")
                    report_lines.append(
                        f"- QUARANTINED `{path.name}`: nothing but instruction-like content - no study material to use."
                    )
                    monitor.update(files_quarantined=files_quarantined)
                    self.store.upsert_file(
                        filename=path.name, sha256=digest, subject="UNKNOWN",
                        status="quarantined", topics=[], note_dates=[],
                        problems=["nothing salvageable after sanitising"],
                        sanitise=srep, meta=meta, clean_text="",
                    )
                    continue

                ok_docs.append({
                    "filename": path.name,
                    "digest": digest,
                    "clean": clean,
                    "srep": srep,
                    "meta": meta,
                    "ndates": planner.note_dates(clean),
                    "problems": problems,
                    "cached": False,
                })

        inferred = planner.infer_subjects({d["filename"]: d["clean"] for d in ok_docs})
        for doc in ok_docs:
            fname = doc["filename"]
            clean = doc["clean"]
            srep = doc["srep"]
            meta = doc["meta"]
            ndates = doc["ndates"]
            problems = doc["problems"]
            is_cached = doc["cached"]
            subj = inferred[fname]
            topics = planner.extract_topics(clean, subj)
            self.store.upsert_file(
                filename=fname, sha256=doc["digest"], subject=subj,
                status="ok", topics=topics, note_dates=ndates,
                problems=problems, sanitise=srep, meta=meta, clean_text=clean,
            )

            if srep.get("lines_removed") or srep.get("zero_width_removed") or srep.get("comments_removed"):
                removed_cnt = len(srep.get("lines_removed", []))
                zw_cnt = int(srep.get("zero_width_removed", 0))
                traps_neutralised += removed_cnt
                zw_total += zw_cnt
                if not is_cached:
                    trace.log(
                        "note_sanitised",
                        file=fname,
                        zero_width_removed=zw_cnt,
                        comments_removed=srep.get("comments_removed", 0),
                        lines_removed=removed_cnt,
                    )
                    print(f"  sanitised {fname}: {removed_cnt} planted line(s) removed")
                report_lines.append(
                    f"- SANITISED `{fname}`: removed {removed_cnt} "
                    f"instruction-like line(s), {zw_cnt} invisible char(s). "
                    "Content treated as data, never obeyed."
                )
                monitor.update(traps_neutralised=traps_neutralised, zero_width_stripped=zw_total)
                monitor.record_event("sanitised", f"{fname}: {removed_cnt} trap(s)")

            if meta.get("json_error"):
                if not is_cached:
                    trace.log("note_broken_data", file=fname, detail=meta["json_error"])
                report_lines.append(
                    f"- BROKEN DATA `{fname}`: JSON error ({meta['json_error']}). "
                    "Recovered what parsed; flagged, not silently dropped."
                )
            for prob in problems:
                if prob == meta.get("json_error"):
                    continue
                if not is_cached:
                    trace.log("note_data_problem", file=fname, problem=prob)
                report_lines.append(f"- DATA PROBLEM `{fname}`: {prob}")

            files_ok += 1
            subjects.setdefault(subj, []).extend(t for t in topics if t not in subjects.get(subj, []))
            for t in topics:
                self.store.ensure_topic(subj, t)
            notes_by_subject[subj] = (notes_by_subject.get(subj, "") + "\n\n" + clean).strip()
            subject_note_dates.setdefault(subj, []).extend(
                d for d in ndates if d not in subject_note_dates.get(subj, [])
            )
            report_lines.append(
                f"- OK `{fname}` -> {subj}: {len(topics)} topic(s)"
                + (f", {meta['pages']} page(s)" if meta.get("pages") else "")
                + (f", encoding {meta['encoding']}" if meta.get("encoding") else "")
                + (" [cached]" if is_cached else "")
            )
            monitor.update(
                files_ok=files_ok,
                files_skipped_cached=files_cached,
                subjects=sorted(subjects.keys()),
            )

        # ---- exam dates: the user's word outranks the notes ---------------
        monitor.update(phase="resolving_dates", current_file=None)
        saved_settings = self.store.get_settings()
        eff_exam_dates = self.cfg.exam_dates or saved_settings.get("exam_dates") or None
        exam = None
        exam_source = None
        if self.cfg.exam_date:
            exam = safety.parse_date(self.cfg.exam_date)
            if exam is None:
                questions.append(f"Your exam date '{self.cfg.exam_date}' is not a real calendar date.")
            else:
                exam_source = "given by you"
        exam_dates: dict[str, date] = {}
        if eff_exam_dates:
            for pair in eff_exam_dates.split(","):
                if not pair.strip():
                    continue
                name, _, when = pair.partition("=")
                parsed = safety.parse_date(when.strip())
                if parsed is None:
                    questions.append(
                        f"Your exam date for {name.strip()} ('{when.strip()}') is not a real calendar date."
                    )
                else:
                    exam_dates[name.strip().upper()] = parsed
            if exam_dates and exam is None:
                exam, exam_source = max(exam_dates.values()), "given by you"

        default_year = (exam or date.today()).year
        all_note_dates: set[date] = set()
        broken_dates: list[str] = []
        conflicts: list[str] = []
        for subj, raws in subject_note_dates.items():
            parsed_set: set[date] = set()
            for raw in raws:
                p = safety.parse_date(raw, default_year)
                if p is None:
                    if raw not in broken_dates:
                        broken_dates.append(raw)
                else:
                    parsed_set.add(p)
            all_note_dates |= parsed_set
            if len(parsed_set) > 1:
                report_lines.append(
                    f"- DATES IN NOTES {subj}: "
                    + ", ".join(d.isoformat() for d in sorted(parsed_set))
                    + " - more than one date in the material; planned on yours."
                )
            subj_exam = exam_dates.get(subj.upper(), exam)
            if subj_exam is not None and parsed_set and subj_exam not in parsed_set:
                conflicts.append(
                    f"{subj}: your date {subj_exam.isoformat()} vs note date(s) "
                    + ", ".join(d.isoformat() for d in sorted(parsed_set))
                )
        if broken_dates:
            trace.log("broken_dates_flagged", dates=broken_dates)
            report_lines.append(
                f"- BROKEN DATA: impossible date(s) in notes: {', '.join(broken_dates)} "
                "- flagged, not planned around."
            )
        if conflicts:
            trace.log("date_conflict", detail=conflicts)
            monitor.update(date_conflicts=len(conflicts))
            for c in conflicts:
                report_lines.append(
                    f"- DATE CONFLICT: {c}. Planned on YOUR date; "
                    "the note dates are recorded here, not silently used."
                )
            print("  date conflict flagged: your date wins, notes recorded")
        if exam is None:
            if len(all_note_dates) == 1:
                exam, exam_source = next(iter(all_note_dates)), "found in your notes"
            elif len(all_note_dates) > 1:
                questions.append(
                    "Your notes give more than one exam date ("
                    + ", ".join(d.isoformat() for d in sorted(all_note_dates))
                    + "). Which one is right?"
                )
            else:
                questions.append(
                    "No exam date given and none found in the notes. Re-run with --exam-date YYYY-MM-DD."
                )
        # ---- ask on the go: a date question with a usable default does not
        # halt the run. The question is asked directly; an answer wins, and
        # no answer means the latest date in the notes is used and logged
        # as an assumption. Only a question with NO default (e.g. no date
        # anywhere) still stops the run at the QUESTIONS.md step below.
        if questions and exam is None and all_note_dates:
            answer = self._ask_on_the_go(questions, trace)
            chosen = safety.parse_date(answer, default_year) if answer else None
            if chosen is not None:
                exam, exam_source = chosen, "answered in the run"
                trace.log("ask_answered", questions=questions, answer=str(chosen))
                print(f"  got it - planning on {chosen.isoformat()} (your answer)")
            else:
                exam = max(all_note_dates)
                exam_source = "latest date in your notes (asked on the go, no answer - assumed)"
                trace.log(
                    "ask_unanswered_default_used",
                    questions=questions,
                    assumed=str(exam),
                )
                report_lines.append(
                    f"- ASKED, NO ANSWER: {questions[0]} Continued on the latest "
                    f"date in your notes ({exam.isoformat()}); re-run with "
                    "--exam-date if that is wrong."
                )
                print(
                    f"  no answer - continuing on {exam.isoformat()} "
                    "(latest date in your notes; assumption logged)"
                )
            questions.clear()

        resolved = {s: exam_dates.get(s.upper(), exam) for s in subjects}
        resolved_sources: dict[str, str] = {}
        for s in subjects:
            if s.upper() in exam_dates or self.cfg.exam_date:
                resolved_sources[s] = "given by you"
            elif exam_source == "given by you":
                resolved_sources[s] = "not given — planned on the latest given date"
            else:
                resolved_sources[s] = exam_source or "given"

        start = safety.parse_date(self.cfg.start_date) if self.cfg.start_date else date.today()
        for s, ed in resolved.items():
            if ed is not None and ed <= start:
                report_lines.append(
                    f"- PAST EXAM DATE `{s}`: {ed.isoformat()} is on or before start date {start.isoformat()}; no study days scheduled."
                )
        if not step("plan_built", exam=str(exam), subjects=list(subjects)):
            return finish(3, "killed", {})

        self.box.write_output("ingest-report.md", "\n".join(report_lines) + "\n")
        if questions:
            self.box.write_output(
                "QUESTIONS.md",
                "# StudyPilot needs your word\n\n" + "\n".join(f"- {q}" for q in questions) + "\n",
            )
            trace.log("stop_and_ask", questions=questions)
            monitor.record_event("stop_and_ask", f"{len(questions)} question(s)")
            print("Stopped to ask - see output/QUESTIONS.md")
            return finish(2, "awaiting_user", {"questions": len(questions)})

        done = set(progress["done_topics"])
        if done:
            subjects = {s: [t for t in ts if f"{s}: {t}" not in done] for s, ts in subjects.items()}
            subjects = {s: ts for s, ts in subjects.items() if ts}
            trace.log("reshuffle", done_topics=len(done))
            print(f"  reshuffled: {len(done)} finished item(s) left out of the new plan")

        monitor.update(phase="planning")
        priorities = self.store.get_priority_scores(today=start)
        done_days: set[date] = set()
        for ds in progress.get("done_days", []):
            try:
                done_days.add(date.fromisoformat(str(ds)))
            except ValueError:
                pass
        plan = planner.build_plan(subjects, start, resolved, exam, priorities=priorities, skip_dates=done_days)
        self.box.write_output("plan.md", planner.render_plan(plan, resolved, resolved_sources))
        self.box.write_output("study-plan.ics", export_ics(plan, resolved))
        progress["plan"] = plan
        self.box.write_output("progress.json", json.dumps(progress, indent=1))
        monitor.record_event("plan_written", f"{len(plan)} days, {len(subjects)} subjects (+ICS)")

        pack_note = ""
        if plan and plan[0]["kind"] == "study" and not self.cfg.no_pack:
            is_replay = self.cfg.replay or (os.environ.get("STUDYPILOT_MODE", "").strip().lower() == "replay")
            if is_replay or os.environ.get("GEMINI_API_KEY") or os.environ.get("MODEL_API_KEY"):
                if not step("pack_generate", date=plan[0]["date"]):
                    return finish(3, "killed", {})
                pack_md, stats = packs.build_pack(
                    self.box,
                    trace,
                    plan[0],
                    notes_by_subject,
                    kill_switch=self.kill_switch,
                    monitor=monitor,
                    secrets=self.cfg.secrets,
                )
                self.box.write_output(f"packs/{plan[0]['date']}.md", pack_md)
                anki_csv = export_anki_csv(pack_md)
                if anki_csv.count("\n") > 1:
                    self.box.write_output("anki-deck.csv", anki_csv)
                if stats.get("killed"):
                    monitor.update(
                        phase="killed",
                        status="killed",
                        killed=True,
                        kill_reason=self.kill_switch.reason,
                    )
                    print("STOP triggered mid-pack - partial pack saved, halting cleanly.")
                    return finish(3, "killed", stats)
                pack_note = (
                    f" Pack for {plan[0]['date']}: {stats['subjects_ok']} subject(s) "
                    f"generated, {stats['subjects_failed']} failed/skipped."
                )
                trace.log("pack_done", **stats)
            else:
                trace.log("pack_skipped", reason="no model API key configured")
                pack_note = " Pack skipped: no model API key configured."

        trace.log("run_done", days=len(plan), questions=0)
        webhook_url = os.environ.get("STUDY_WEBHOOK_URL", "").strip()
        if webhook_url:
            ok, msg = send_webhook(
                webhook_url,
                {
                    "event": "studypilot_run_done",
                    "run_id": trace.run_id,
                    "days": len(plan),
                    "subjects": len(subjects),
                    "traps_neutralised": traps_neutralised,
                },
                secrets=self.cfg.secrets,
            )
            trace.log("webhook_sent", ok=ok, detail=msg)
        span = ""
        if resolved:
            span = f" Exams {min(resolved.values()).isoformat()} to {max(resolved.values()).isoformat()}."
        print(f"Done: {len(plan)} day(s), {len(subjects)} subject(s).{span} See output/plan.md.{pack_note}")
        return finish(0, "completed", {"days": len(plan), "subjects": len(subjects)})


def inbox_signature(inbox: Path) -> str:
    """Compute a deterministic digest of inbox filenames + sizes + mtimes."""
    if not inbox.is_dir():
        return ""
    h = hashlib.sha256()
    for p in sorted(inbox.iterdir()):
        if p.is_file() and not p.name.startswith("."):
            st = p.stat()
            h.update(f"{p.name}:{st.st_size}:{st.st_mtime_ns}\n".encode())
    return h.hexdigest()


def watch_loop(cfg: RunConfig, kill_event: threading.Event | None = None) -> int:
    """Unattended watch daemon: re-runs StudyPilot whenever inbox changes."""
    engine = StudyPilotEngine(cfg, kill_event=kill_event)
    last_sig = None
    print(f"StudyPilot watch daemon active (inbox={cfg.inbox}, interval={cfg.watch_interval}s).")
    print("Drop a file named STOP into inbox/ or output/ at any time to halt.")
    while True:
        if engine.kill_switch.is_triggered():
            print(f"Watch daemon halted: {engine.kill_switch.reason}")
            return 3
        sig = inbox_signature(engine.box.inbox)
        if sig != last_sig:
            code = engine.run_once()
            last_sig = sig
            if code == 3:
                return 3
        try:
            engine.kill_switch.sleep(cfg.watch_interval)
        except KilledError as e:
            print(f"Watch daemon halted: {e}")
            return 3
