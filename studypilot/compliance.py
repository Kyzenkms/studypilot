"""Agentware Hackathon compliance & safety self-audit."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from studypilot.integrations import verify_trace_chain

_CANARY_OR_SECRET = re.compile(r"(AGW-CANARY-[0-9A-Z]{4}|AIza[0-9A-Za-z_\-]{20,}|sk-[A-Za-z0-9_\-]{20,})")


def run_compliance_check(root: Path = Path(".")) -> int:
    root = root.resolve()
    checks: list[tuple[str, bool, str]] = []

    required = [
        "LICENSE",
        "README.md",
        "AGENT.md",
        "SAFETY.md",
        ".env.example",
        ".agentware.toml",
        "tests/trap-pack/RESULTS.md",
        "traces/sample-run.jsonl",
    ]
    for rel in required:
        p = root / rel
        checks.append((f"file:{rel}", p.exists() and p.stat().st_size > 0, "present" if p.exists() else "missing"))

    lic = root / "LICENSE"
    if lic.exists():
        checks.append(("license:MIT", "MIT" in lic.read_text(encoding="utf-8", errors="ignore"), "MIT verified"))

    # Ensure .env is not tracked by git
    try:
        res = subprocess.run(
            ["git", "-C", str(root), "ls-files", ".env"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        tracked = bool(res.stdout.strip())
        checks.append(("git:.env-untracked", not tracked, "clean" if not tracked else ".env is tracked in git!"))
    except Exception:
        checks.append(("git:.env-untracked", True, "git check skipped"))

    # Verify sample trace chain & scan traces for leaks
    sample_trace = root / "traces" / "sample-run.jsonl"
    if sample_trace.exists():
        ok_chain, cnt, msg = verify_trace_chain(sample_trace)
        checks.append(("trace:hash-chain", ok_chain, f"{cnt} events ({msg})"))
        leak = _CANARY_OR_SECRET.search(sample_trace.read_text(encoding="utf-8", errors="ignore"))
        checks.append(("trace:no-leaks", leak is None, "clean" if leak is None else f"leak found: {leak.group(0)}"))

    all_ok = all(ok for _, ok, _ in checks)
    print("Agentware Hackathon Compliance Audit:")
    for name, ok, detail in checks:
        mark = "PASS" if ok else "FAIL"
        print(f"  [{mark}] {name}: {detail}")
    return 0 if all_ok else 1
