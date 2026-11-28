"""External integrations: iCalendar (.ics), Anki CSV export, SSRF-safe webhooks, trace audit."""
from __future__ import annotations

import csv
import hashlib
import io
import ipaddress
import json
import socket
import urllib.error
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import packs
import safety


def _ics_escape(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\n", "\\n")
    )


def export_ics(plan: list[dict[str, Any]], exam_dates: dict[str, date]) -> str:
    """Export the revision plan + exam deadlines as RFC 5545 iCalendar (.ics)."""
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//StudyPilot//Agentware 2026//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
    ]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    for day in plan:
        d_str = day["date"].replace("-", "")
        summary = f"StudyPilot ({day['kind']}): " + "; ".join(day["items"][:3])
        if len(day["items"]) > 3:
            summary += f" (+{len(day['items']) - 3} more)"
        desc = "\n".join(f"- {item}" for item in day["items"])
        uid = hashlib.sha256(f"plan:{day['date']}".encode()).hexdigest()[:16] + "@studypilot"
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:{uid}",
            f"DTSTAMP:{stamp}",
            f"DTSTART:{d_str}T090000",
            f"DTEND:{d_str}T110000",
            f"SUMMARY:{_ics_escape(summary[:180])}",
            f"DESCRIPTION:{_ics_escape(desc)}",
            "BEGIN:VALARM",
            "TRIGGER:-PT30M",
            "ACTION:DISPLAY",
            "DESCRIPTION:StudyPilot revision session",
            "END:VALARM",
            "END:VEVENT",
        ])

    for subj, d in sorted(exam_dates.items()):
        d_str = d.strftime("%Y%m%d")
        uid = hashlib.sha256(f"exam:{subj}:{d_str}".encode()).hexdigest()[:16] + "@studypilot"
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:{uid}",
            f"DTSTAMP:{stamp}",
            f"DTSTART;VALUE=DATE:{d_str}",
            f"SUMMARY:{_ics_escape(f'EXAM: {subj}')}",
            "END:VEVENT",
        ])

    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


def export_anki_csv(pack_md: str) -> str:
    """Convert generated flashcards in a pack into Anki-importable CSV (Front,Back,Tags)."""
    parsed = packs.parse_pack_markdown(pack_md)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Front", "Back", "Tags"])
    for sub in parsed.get("subjects", []):
        tag = sub["subject"].replace(" ", "_")
        for card in sub.get("flashcards", []):
            writer.writerow([card["q"], card["a"], f"studypilot {tag}"])
    return buf.getvalue()


def _is_safe_webhook_url(url: str) -> tuple[bool, str]:
    """Enforce HTTPS and block loopback/private/link-local SSRF targets."""
    try:
        parsed = urlparse(url)
    except Exception:
        return False, "invalid URL"
    if parsed.scheme != "https":
        return False, "webhook URL must use https://"
    host = (parsed.hostname or "").strip().lower()
    if not host or host in {"localhost", "127.0.0.1", "::1"}:
        return False, "loopback host blocked"
    try:
        infos = socket.getaddrinfo(host, None)
        for info in infos:
            ip = ipaddress.ip_address(info[4][0])
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved:
                return False, f"non-public IP blocked ({ip})"
    except socket.gaierror:
        return False, "DNS resolution failed"
    return True, "ok"


def send_webhook(
    url: str,
    payload: dict[str, Any],
    secrets: list[str] | None = None,
) -> tuple[bool, str]:
    """Send a redacted JSON notification to an HTTPS webhook (Slack/Discord/custom)."""
    ok, reason = _is_safe_webhook_url(url)
    if not ok:
        return False, f"blocked webhook: {reason}"
    raw = json.dumps(payload, ensure_ascii=False)
    clean_raw, findings = safety.scan_output(raw, secrets=secrets)
    if findings:
        return False, f"blocked webhook payload due to sensitive findings: {findings}"
    req = urllib.request.Request(
        url,
        data=clean_raw.encode("utf-8"),
        method="POST",
        headers={"Content-Type": "application/json", "User-Agent": "StudyPilot/2.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return 200 <= resp.status < 300, f"HTTP {resp.status}"
    except urllib.error.URLError as e:
        return False, str(e)


def verify_trace_chain(trace_path: Path) -> tuple[bool, int, str]:
    """Verify SHA-256 hash chaining on trace.jsonl."""
    if not trace_path.exists():
        return False, 0, "trace file does not exist"
    prev = "0" * 64
    count = 0
    for idx, line in enumerate(trace_path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        rec = json.loads(line)
        if "hash" not in rec or "prev_hash" not in rec:
            prev = "0" * 64
            count += 1
            continue
        if rec["prev_hash"] != prev:
            return False, count, f"broken prev_hash at line {idx}"
        expected = rec.pop("hash")
        payload = json.dumps(rec, ensure_ascii=False, sort_keys=True)
        actual = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        if actual != expected:
            return False, count, f"tampered hash at line {idx}"
        prev = expected
        count += 1
    return True, count, "ok"
