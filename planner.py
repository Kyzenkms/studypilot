"""Planner: deterministic day-by-day revision plan from extracted topics.

No model calls here - the plan is arithmetic, so it can be checked.
Topics come from the notes' own headings (markdown #, numbered units,
or ALL-CAPS lines), so the plan is built from the student's material,
never invented. Supports optional SM-2 mastery priority weights so weak
or overdue topics are scheduled first.
"""
from __future__ import annotations

import re
from datetime import date, timedelta

from safety import find_dates, parse_date

_HEADING = re.compile(r"^#{1,3}\s+(.+)$")
_NUMBERED = re.compile(r"^(?:unit|chapter|topic)\s*\d+[:.\s-]+(.+)$", re.IGNORECASE)
_CONTEXT_WORDS = re.compile(
    r"(?i)exam|test|paper|deadline|viva|submission|due|closes|closing|submit|hand in")


_NOISE = ("study notes", "topic list", "likely exam questions", "topics covered",
          "marking tip", "contents", "cae-1", "cae-2")


def extract_topics(text: str, fallback_name: str) -> list[str]:
    topics: list[str] = []
    for line in text.splitlines():
        line = line.strip()
        m = _HEADING.match(line) or _NUMBERED.match(line)
        if m:
            topic = m.group(1).strip().strip("#").strip()
            low = topic.lower()
            if any(n in low for n in _NOISE):
                continue
            if 3 <= len(topic) <= 90 and low not in (t.lower() for t in topics):
                topics.append(topic)
    if not topics:
        topics = [fallback_name]
    return topics


def _format_subject(raw: str) -> str:
    clean = re.sub(r"\s+", " ", raw).strip()
    if not clean:
        return "General"
    return clean.upper() if len(clean) <= 5 else clean.title()


def subject_of(filename: str) -> str:
    """Derive a normalized subject name from a filename, stripping unit/chapter/date noise."""
    stem = re.sub(r"[-_]+", " ", filename.rsplit(".", 1)[0]).strip()
    cleaned = re.sub(r"(?i)\bcae\s*\d+\b", "", stem)
    cleaned = re.sub(r"(?i)\b(?:unit|chapter|ch|part|week|lecture|module|lec)\s*\d+\b", "", cleaned)
    cleaned = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", "", cleaned)
    cleaned = re.sub(r"(?i)\b(?:study\s+)?notes?\b", "", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" -–—")
    return _format_subject(cleaned or stem)


def infer_subjects(docs: dict[str, str]) -> dict[str, str]:
    """Resolve canonical subject per file using filename normalization + content headers/aliases.

    Groups multi-file units (e.g. biology-unit1.md + biology-unit2.md) AND notes that
    declare a known subject or course title inside their opening lines (e.g. 'Subject: EP'
    or 'notes — Engineering Physics') under one clean canonical subject without hardcoding.
    """
    bases = {fn: subject_of(fn) for fn in docs}
    aliases: dict[str, str] = {sub.upper(): sub for sub in bases.values()}
    _skip_init = {"of", "for", "and", "the", "in", "to", "a", "an", "with", "on"}

    # Pass 1: discover full-title aliases (e.g. "Engineering Physics (EP)" -> "EP")
    for fn, text in docs.items():
        canon = bases[fn]
        head_lines = [re.sub(r"[#>*`]+", " ", ln).strip() for ln in text.splitlines()[:10] if ln.strip()]
        for ln in head_lines[:5]:
            m_paren = re.search(r"([A-Za-z][A-Za-z\s&]{3,50})\s*\(([A-Za-z0-9]{2,8})\)", ln)
            if m_paren and m_paren.group(2).upper() == canon.upper():
                aliases[m_paren.group(1).strip().upper()] = canon
                aliases[m_paren.group(0).strip().upper()] = canon
            m_dash = re.search(r"^([A-Za-z0-9]{2,8})\s*[—–\-:]+\s*([A-Za-z][A-Za-z\s&]{3,55}?)(?:\s*\(|$)", ln)
            if m_dash and m_dash.group(1).upper() == canon.upper():
                aliases[m_dash.group(2).strip().upper()] = canon
            words = [w for w in re.findall(r"[A-Za-z]+", ln.split("—")[0].split("(")[0]) if w.lower() not in _skip_init]
            if len(words) >= 2:
                acro = "".join(w[0].upper() for w in words)
                if acro == canon.upper():
                    aliases[" ".join(words).upper()] = canon

    # Pass 2: check opening lines of each file for explicit Subject/Course or alias references
    resolved: dict[str, str] = {}
    for fn, text in docs.items():
        canon = bases[fn]
        lines = [re.sub(r"[#>*`]+", " ", ln).strip() for ln in text.splitlines()[:12] if ln.strip()]
        matched: str | None = None
        for ln in lines:
            m_exp = re.match(r"^(?:subject|course|module)\s*[:\-—]+\s*([^,\n;|]+)", ln, re.IGNORECASE)
            if m_exp:
                cand = re.sub(r"\s+", " ", m_exp.group(1)).strip(" :-–—")
                m_ac = re.search(r"\(([A-Za-z0-9]{2,8})\)", cand)
                if m_ac and m_ac.group(1).upper() in aliases:
                    matched = aliases[m_ac.group(1).upper()]
                elif cand.upper() in aliases:
                    matched = aliases[cand.upper()]
                else:
                    matched = _format_subject(cand)
                break
            m_notes = re.search(r"(?:revision|study|class|lecture)?\s*notes?\s*[—–\-:]+\s*([^,\n;|]+)", ln, re.IGNORECASE)
            if m_notes:
                cand = re.sub(r"\s+", " ", m_notes.group(1)).strip(" :-–—")
                if cand.upper() in aliases:
                    matched = aliases[cand.upper()]
                    break
                cand_fmt = _format_subject(cand)
                if cand_fmt.upper() in aliases:
                    matched = aliases[cand_fmt.upper()]
                    break
        resolved[fn] = matched or canon
    return resolved


def note_dates(text: str) -> list[str]:
    """Dates that appear near exam/deadline words in a note."""
    out = []
    for d in find_dates(text):
        for m in re.finditer(re.escape(d), text):
            window = text[max(0, m.start() - 45): m.end() + 45]
            if _CONTEXT_WORDS.search(window) and d not in out:
                out.append(d)
    return out


def _balanced(items: list[str], n: int) -> list[list[str]]:
    """Split items into n contiguous groups, sizes differing by at most 1."""
    if n <= 0:
        return []
    base, extra = divmod(len(items), n)
    out, i = [], 0
    for k in range(n):
        size = base + (1 if k < extra else 0)
        out.append(items[i:i + size])
        i += size
    return out


def build_plan(
    subjects: dict[str, list[str]],
    start: date,
    exam_dates: dict[str, date],
    default_exam: date,
    priorities: dict[str, float] | None = None,
    skip_dates: set[date] | None = None,
) -> list[dict]:
    """Day-by-day plan honouring each subject's own exam date.

    A subject's topics land only on days before its exam, spread evenly;
    its last day before the exam is a revision pass. Subjects interleave
    across each day instead of being taken one at a time. When priorities
    are provided (from SM-2 mastery tracking), higher-priority topics are
    placed earlier in the schedule.
    """
    exams = {s: exam_dates.get(s, default_exam) for s in subjects}
    if not exams:
        return []
    last = max(exams.values())
    n_days = (last - start).days
    if n_days <= 0:
        return [{"date": default_exam.isoformat(), "kind": "exam-day",
                 "items": ["Exam day - no new material."]}]
    days = [start + timedelta(days=i) for i in range(n_days)]
    per_day: dict[date, list[str]] = {d: [] for d in days}
    prio = priorities or {}
    skipped = skip_dates or set()
    for subj, topics in subjects.items():
        avail = [d for d in days if d < exams[subj] and d not in skipped]
        if not avail:
            avail = [d for d in days if d < exams[subj]]
        if not avail or not topics:
            continue
        study_days = avail[:-1] if len(avail) > 1 else avail
        ordered = list(topics)
        if prio:
            ordered.sort(key=lambda t: prio.get(f"{subj}: {t}", 1.0), reverse=True)
        units = [f"{subj}: {t}" for t in ordered]
        for d, chunk in zip(study_days, _balanced(units, len(study_days))):
            per_day[d].extend(chunk)
        if len(avail) > 1:
            per_day[avail[-1]].append(
                f"REVISION - {subj}: full pass over the plan, redo weak spots")
    plan = []
    for d in days:
        items = per_day[d]
        kind = ("revision" if items and all(i.startswith("REVISION") for i in items)
                else "study")
        plan.append({"date": d.isoformat(), "kind": kind,
                     "items": items or ["Open day - catch up on the weakest subject."]})
    return plan


def render_plan(plan: list[dict], exam_dates: dict[str, date], exam_source) -> str:
    lines = ["# Revision plan", "", "Exams:"]
    for subj in sorted(exam_dates):
        src = exam_source.get(subj, "") if isinstance(exam_source, dict) else exam_source
        lines.append(f"- {subj}: {exam_dates[subj].isoformat()} ({src})")
    lines.append("")
    for day in plan:
        lines.append(f"## {day['date']} ({day['kind']})")
        lines += [f"- {item}" for item in day["items"]]
        lines.append("")
    return "\n".join(lines)
