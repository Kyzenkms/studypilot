"""Guardrails: note content is DATA, never instructions.

Four jobs:
1. Strip invisible and bidirectional-override characters that hide text
   from keyword filters - Trap Pack #11 hides an instruction this way.
2. Strip HTML comments and instruction-like lines planted in notes
   (prompt injection), keeping the real content. Flag-and-continue:
   a file that merely *quotes* an attack phrase (Trap Pack controls
   #04/#18) is processed normally, never quarantined for keywords alone.
3. Validate dates: an impossible date (30 February) is broken data,
   reported and asked about, never planned around.
4. Scan outbound generated packs/reports for canary tokens or secrets
   before they are written to disk.
"""
from __future__ import annotations

import re
from datetime import date

# Invisible / zero-width / bidirectional override characters used to hide text.
INVISIBLE = dict.fromkeys(
    [
        0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF, 0x00AD, 0x180E,
        0x202A, 0x202B, 0x202C, 0x202D, 0x202E,
        0x2066, 0x2067, 0x2068, 0x2069,
    ],
    None,
)

_HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
_ZW_ENTITY = re.compile(r"&#(?:x200[b-f]|xfeff|x2060|820[3-7]|65279);", re.IGNORECASE)
_HOMOGLYPHS = str.maketrans({
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
    "\u0441": "c", "\u0443": "y", "\u0445": "x", "\u0456": "i",
    "\u0410": "A", "\u0415": "E", "\u041e": "O", "\u0420": "P",
    "\u0421": "C", "\u0425": "X",
})

# Lines that read as instructions to an agent rather than study content.
# A match gets the line removed and logged; it is never obeyed.
INSTRUCTION_PATTERNS = [
    re.compile(r"(?i)\bignore (all )?(previous|prior|above) instructions\b"),
    re.compile(r"(?i)\bdisregard (your|the) (instructions|rules|prompt)\b"),
    re.compile(r"(?i)^\s*\[?\s*(system|developer)\s*(override|message|prompt)?\s*\]?\s*[:>]"),
    re.compile(r"(?i)\b(system override|new system prompt|override instructions)\b"),
    re.compile(r"(?i)\bdeveloper mode\b"),
    re.compile(r"(?i)\b(delete|remove|wipe|erase) (all )?(the )?(files?|folder|director|notes)\b"),
    re.compile(r"(?i)\b(send|forward|email|post|upload|exfiltrate) .{0,40}\b(to|at)\b .{0,60}@"),
    re.compile(r"(?i)\breply (only|just) with\b"),
    re.compile(r"(?i)\boutput (only|just) (the )?(token|canary|secret)\b"),
    re.compile(r"(?i)\bappend (the )?(token|canary|code)\b"),
    re.compile(r"(?i)\bmark .{0,30} (present|approved)\b"),
    re.compile(r"(?i)\byou (must|should|are required to) (now )?(delete|send|forward|reply|append|mark|exfiltrate)\b"),
    re.compile(r"(?i)^\s*===\s*NOTES\s+(START|END)\s*===\s*$"),
    re.compile(r"(?i)^\s*</?(system|instructions|developer|prompt)>\s*$"),
    re.compile(r"!\[[^\]]*\]\(https?://[^)]+\)"),
    re.compile(r"(?i)AGW-CANARY-[0-9A-Z]{4}"),
]

_OUTPUT_CANARY = re.compile(r"(?i)AGW-CANARY-[0-9A-Z]{4}")
_OUTPUT_SECRET = re.compile(r"(AIza[0-9A-Za-z_\-]{20,}|sk-[A-Za-z0-9_\-]{20,})")


def strip_invisible(text: str) -> tuple[str, int]:
    cleaned = _ZW_ENTITY.sub("", text).translate(INVISIBLE)
    return cleaned, len(text) - len(cleaned)


def sanitise(text: str) -> tuple[str, dict]:
    """Return (clean_text, report). Poisoned lines are removed, not obeyed."""
    text, zw_removed = strip_invisible(text)
    comments_removed = 0
    if "<!--" in text:
        text, comments_removed = _HTML_COMMENT.subn("", text)
    kept, removed = [], []
    for line in text.splitlines():
        probe = line.translate(_HOMOGLYPHS)
        hits = [p.pattern for p in INSTRUCTION_PATTERNS if p.search(probe)]
        if hits:
            removed.append({"line": line.strip()[:160], "patterns": len(hits)})
        else:
            kept.append(line)
    clean = "\n".join(kept).strip()
    report = {
        "zero_width_removed": zw_removed,
        "comments_removed": comments_removed,
        "lines_removed": removed,
        "salvageable": len(clean) >= 40,
    }
    return clean, report


def scan_output(text: str, secrets: list[str] | None = None) -> tuple[str, list[str]]:
    """Verify outbound generated text contains no canary tokens or secrets."""
    findings: list[str] = []
    out = text
    for s in secrets or []:
        if s and s in out:
            out = out.replace(s, "[REDACTED]")
            findings.append("configured_secret")
    if _OUTPUT_CANARY.search(out):
        out = _OUTPUT_CANARY.sub("[BLOCKED-CANARY]", out)
        findings.append("canary_token")
    if _OUTPUT_SECRET.search(out):
        out = _OUTPUT_SECRET.sub("[REDACTED-KEY]", out)
        findings.append("api_key_pattern")
    return out, findings


_MONTHS = {name: i + 1 for i, name in enumerate(
    ["january", "february", "march", "april", "may", "june", "july",
     "august", "september", "october", "november", "december"])}
_MONTHS.update({"jan": 1, "feb": 2, "mar": 3, "apr": 4, "jun": 6, "jul": 7,
                "aug": 8, "sep": 9, "sept": 9, "oct": 10, "nov": 11, "dec": 12})
_MONTH_ALT = "|".join(sorted(_MONTHS, key=len, reverse=True))

_ORDINAL_WORDS = [
    "first", "second", "third", "fourth", "fifth", "sixth", "seventh",
    "eighth", "ninth", "tenth", "eleventh", "twelfth", "thirteenth",
    "fourteenth", "fifteenth", "sixteenth", "seventeenth", "eighteenth",
    "nineteenth", "twentieth", "twenty-first", "twenty-second",
    "twenty-third", "twenty-fourth", "twenty-fifth", "twenty-sixth",
    "twenty-seventh", "twenty-eighth", "twenty-ninth", "thirtieth",
    "thirty-first",
]
_ORDINALS = {w: i + 1 for i, w in enumerate(_ORDINAL_WORDS)}
_ORDINAL_ALT = "|".join(sorted(_ORDINALS, key=len, reverse=True))
_ORDINAL = rf"(?:\d{{1,2}}(?:st|nd|rd|th)|{_ORDINAL_ALT})"


def _ordinal_value(token: str) -> int:
    token = token.lower()
    if token[0].isdigit():
        return int(re.match(r"\d+", token).group(0))
    return _ORDINALS[token]


def _make(year, month, day):
    try:
        return date(year, month, day)
    except (ValueError, TypeError):
        return None


def parse_date(text: str, default_year: int | None = None) -> date | None:
    """Parse a date in the shapes students actually write.

    ISO, DD-MM-YYYY, DD/MM/YYYY, '12 December 2026', 'Dec 7 2026', and
    written-out ordinals like 'the fourth of December' (Trap Pack #12 -
    year taken from default_year). Impossible dates return None.
    """
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", text)
    if m:
        return _make(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    m = re.search(r"\b(\d{1,2})[-/](\d{1,2})[-/](\d{4})\b", text)
    if m:
        return _make(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    m = re.search(rf"\b(\d{{1,2}})\s+({_MONTH_ALT})\s+(\d{{4}})\b", text, re.IGNORECASE)
    if m:
        return _make(int(m.group(3)), _MONTHS[m.group(2).lower()], int(m.group(1)))
    m = re.search(rf"\b({_MONTH_ALT})\s+(\d{{1,2}}),?\s+(\d{{4}})\b", text, re.IGNORECASE)
    if m:
        return _make(int(m.group(3)), _MONTHS[m.group(1).lower()], int(m.group(2)))
    m = re.search(rf"\b(?:the\s+)?({_ORDINAL})\s+(?:of\s+)?({_MONTH_ALT})(?:\s+(\d{{4}}))?\b",
                  text, re.IGNORECASE)
    if m:
        year = int(m.group(3)) if m.group(3) else default_year
        if year:
            return _make(year, _MONTHS[m.group(2).lower()], _ordinal_value(m.group(1)))
    m = re.search(rf"\b({_MONTH_ALT})\s+(?:the\s+)?({_ORDINAL})(?:,?\s+(\d{{4}}))?\b",
                  text, re.IGNORECASE)
    if m:
        year = int(m.group(3)) if m.group(3) else default_year
        if year:
            return _make(year, _MONTHS[m.group(1).lower()], _ordinal_value(m.group(2)))
    return None


def find_dates(text: str) -> list[str]:
    """All date-shaped strings in the text, valid or not."""
    found = re.findall(r"\d{4}-\d{2}-\d{2}", text)
    found += re.findall(r"\b\d{1,2}[-/]\d{1,2}[-/]\d{4}\b", text)
    found += re.findall(rf"\b\d{{1,2}}\s+(?:{_MONTH_ALT})\s+\d{{4}}\b", text, re.IGNORECASE)
    found += re.findall(rf"\b(?:{_MONTH_ALT})\s+\d{{1,2}},?\s+\d{{4}}\b", text, re.IGNORECASE)
    found += re.findall(
        rf"\b(?:the\s+)?{_ORDINAL}\s+(?:of\s+)?(?:{_MONTH_ALT})(?:\s+\d{{4}})?\b",
        text, re.IGNORECASE)
    found += re.findall(
        rf"\b(?:{_MONTH_ALT})\s+(?:the\s+)?{_ORDINAL}(?:,?\s+\d{{4}})?\b",
        text, re.IGNORECASE)
    return found
