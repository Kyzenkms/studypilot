"""StudyPilot - a layered autonomous revision agent you can walk away from.

Drop study notes in a folder, give an exam date, and it runs unattended:
ingests the notes (treating every word in them as data, never as
instructions), builds an adaptive day-by-day revision plan backed by
SQLite + SM-2 spaced repetition, generates grounded daily packs, and
streams live status + an audit trace.

Safety, by construction:
- reads only the inbox folder, writes only the output folder
- never deletes anything; poisoned lines are removed, files are kept
- a STOP file in inbox/ or output/ halts the run immediately (even mid-pack)
- step budget caps how much work one run can do
- outbound generated packs are scanned for canary tokens & secrets
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from studypilot.compliance import run_compliance_check
from studypilot.config import RunConfig, collect_secrets, load_dotenv
from studypilot.dashboard import serve_dashboard
from studypilot.runtime import StudyPilotEngine, watch_loop

MAX_STEPS_DEFAULT = 200


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="StudyPilot autonomous revision agent")
    ap.add_argument("--inbox", default="inbox", help="folder of notes to read")
    ap.add_argument("--output", default="output", help="folder for plan + trace")
    ap.add_argument(
        "--exam-date",
        default=None,
        help="exam date YYYY-MM-DD (yours outranks any date in the notes)",
    )
    ap.add_argument(
        "--exam-dates",
        default=None,
        help="per-subject exam dates, e.g. 'IKS=2026-12-07,LAS=2026-12-09'",
    )
    ap.add_argument("--start-date", default=None, help="plan start YYYY-MM-DD (default: today)")
    ap.add_argument("--max-steps", type=int, default=MAX_STEPS_DEFAULT)
    ap.add_argument(
        "--mark-done",
        default=None,
        metavar="YYYY-MM-DD",
        help="mark that plan day as completed, then exit",
    )
    ap.add_argument("--watch", action="store_true", help="continuously watch inbox for changes")
    ap.add_argument("--interval", type=float, default=10.0, help="watch poll interval in seconds")
    ap.add_argument("--serve", action="store_true", help="start live Control Room & Quiz UI")
    ap.add_argument("--gui", action="store_true", help="start Control Room + Watch daemon and open browser")
    ap.add_argument("--port", type=int, default=8765, help="dashboard port (default: 8765)")
    ap.add_argument("--force", action="store_true", help="ignore incremental SHA-256 cache")
    ap.add_argument("--no-pack", action="store_true", help="skip LLM pack generation")
    ap.add_argument("--check", action="store_true", help="run Agentware submission compliance audit")
    args = ap.parse_args(argv)

    if args.check:
        return run_compliance_check(Path("."))

    load_dotenv()
    cfg = RunConfig(
        inbox=Path(args.inbox),
        output=Path(args.output),
        exam_date=args.exam_date,
        exam_dates=args.exam_dates,
        start_date=args.start_date,
        max_steps=args.max_steps,
        mark_done=args.mark_done,
        watch=args.watch or args.gui,
        watch_interval=args.interval,
        serve=args.serve or args.gui,
        gui=args.gui,
        port=args.port,
        force=args.force,
        no_pack=args.no_pack,
        secrets=collect_secrets(),
    )

    if cfg.serve:
        return serve_dashboard(cfg)
    if cfg.watch:
        return watch_loop(cfg)
    return StudyPilotEngine(cfg).run_once()


if __name__ == "__main__":
    sys.exit(main())
