"""Local zero-dependency BM25 chunked RAG for small / low-context / dumb models.

Instead of dumping 30k chars of raw notes into a small model's context window
(which causes truncation, hallucination, or prompt drift), this module:
1. Splits sanitised notes into heading-aware, overlapping chunks.
2. Ranks chunks against today's revision topics using BM25.
3. Packs only the highest-signal chunks inside a strict character budget
   (default 6,000 chars, configurable via RAG_CHAR_BUDGET).
4. Provides a deterministic extractive fallback if a weak model fails format checks.
"""
from __future__ import annotations

import math
import os
import re
from collections import Counter
from dataclasses import dataclass
from typing import Any

_WORD = re.compile(r"[a-z0-9]{2,}")
_STOPWORDS = frozenset({
    "the", "and", "for", "that", "this", "with", "from", "are", "was", "were",
    "have", "has", "had", "not", "but", "can", "will", "into", "about", "what",
    "when", "where", "which", "their", "there", "these", "those", "also", "such",
    "only", "more", "most", "than", "then", "each", "some", "used", "using",
})


def tokenize(text: str) -> list[str]:
    return [w for w in _WORD.findall(text.lower()) if w not in _STOPWORDS]


@dataclass
class NoteChunk:
    chunk_id: int
    section: str
    text: str
    tokens: list[str]


def chunk_notes(notes: str, max_chars: int = 850, overlap_lines: int = 2) -> list[NoteChunk]:
    """Split markdown/text notes into heading-tagged chunks."""
    chunks: list[NoteChunk] = []
    cur_section = "General"
    buf: list[str] = []
    buf_len = 0

    def flush() -> None:
        nonlocal buf, buf_len
        joined = "\n".join(buf).strip()
        if joined:
            chunks.append(
                NoteChunk(
                    chunk_id=len(chunks) + 1,
                    section=cur_section,
                    text=joined,
                    tokens=tokenize(f"{cur_section} {joined}"),
                )
            )
        if overlap_lines > 0 and len(buf) > overlap_lines:
            tail = buf[-overlap_lines:]
            buf = list(tail)
            buf_len = sum(len(x) + 1 for x in buf)
        else:
            buf = []
            buf_len = 0

    for raw in notes.splitlines():
        line = raw.rstrip()
        if line.lstrip().startswith("#"):
            if buf:
                flush()
                buf = []
                buf_len = 0
            cur_section = line.lstrip("# ").strip() or cur_section
            buf.append(line)
            buf_len += len(line) + 1
            continue
        if buf_len + len(line) + 1 > max_chars and buf:
            flush()
        buf.append(line)
        buf_len += len(line) + 1

    if buf:
        flush()
    return chunks


class BM25Index:
    """Lightweight BM25 ranker over NoteChunk objects."""

    def __init__(self, chunks: list[NoteChunk], k1: float = 1.5, b: float = 0.75):
        self.chunks = chunks
        self.k1 = k1
        self.b = b
        self.n_docs = len(chunks)
        self.doc_freqs: Counter[str] = Counter()
        self.term_freqs: list[Counter[str]] = []
        total_len = 0
        for ch in chunks:
            tf = Counter(ch.tokens)
            self.term_freqs.append(tf)
            total_len += len(ch.tokens)
            for term in tf:
                self.doc_freqs[term] += 1
        self.avg_len = (total_len / self.n_docs) if self.n_docs else 1.0

    def score(self, query_tokens: list[str], idx: int) -> float:
        if not self.chunks or not query_tokens:
            return 0.0
        tf_map = self.term_freqs[idx]
        doc_len = len(self.chunks[idx].tokens) or 1
        total = 0.0
        for q in query_tokens:
            df = self.doc_freqs.get(q, 0)
            if df == 0:
                continue
            idf = math.log(1.0 + (self.n_docs - df + 0.5) / (df + 0.5))
            tf = tf_map.get(q, 0)
            denom = tf + self.k1 * (1.0 - self.b + self.b * (doc_len / self.avg_len))
            total += idf * ((tf * (self.k1 + 1.0)) / denom) if denom else 0.0
        return total

    def search(self, query: str, top_k: int = 8) -> list[tuple[NoteChunk, float]]:
        q_tokens = tokenize(query)
        if not q_tokens:
            return [(ch, 1.0) for ch in self.chunks[:top_k]]
        scored = []
        q_low = query.lower()
        for idx, ch in enumerate(self.chunks):
            s = self.score(q_tokens, idx)
            # Boost exact section heading overlap
            if ch.section.lower() in q_low or any(t in ch.section.lower() for t in q_tokens):
                s += 1.25
            scored.append((ch, s))
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:top_k]


def retrieve_detailed(
    notes: str,
    query: str,
    char_budget: int | None = None,
    top_k: int = 8,
) -> dict[str, object]:
    """Return retrieved context plus per-chunk metadata & budget usage for context inspection."""
    budget = char_budget or int(os.environ.get("RAG_CHAR_BUDGET", "6000"))
    chunks = chunk_notes(notes)
    if not chunks:
        ctx = notes[:budget]
        return {
            "context": ctx,
            "chunks": [],
            "total_chunks": 0,
            "selected_chunks": 0,
            "used_chars": len(ctx),
            "budget_chars": budget,
        }

    index = BM25Index(chunks)
    ranked = index.search(query, top_k=max(top_k, 8))
    selected: list[tuple[NoteChunk, float]] = []
    used = 0
    for ch, sc in ranked:
        block = f"[{ch.section} | chunk {ch.chunk_id}]\n{ch.text}"
        if used + len(block) + 2 > budget and selected:
            continue
        selected.append((ch, sc))
        used += len(block) + 2
        if used >= budget:
            break

    selected.sort(key=lambda item: item[0].chunk_id)
    context = "\n\n".join(f"[{c.section} | chunk {c.chunk_id}]\n{c.text}" for c, _ in selected)[:budget]
    meta_chunks = [
        {
            "chunk_id": c.chunk_id,
            "section": c.section,
            "score": round(sc, 2),
            "chars": len(c.text),
            "preview": c.text[:180],
        }
        for c, sc in selected
    ]
    return {
        "context": context,
        "chunks": meta_chunks,
        "total_chunks": len(chunks),
        "selected_chunks": len(selected),
        "used_chars": len(context),
        "budget_chars": budget,
    }


def retrieve_context(
    notes: str,
    topics: list[str],
    char_budget: int | None = None,
    top_k: int = 8,
) -> tuple[str, dict[str, int]]:
    """Retrieve the top-K BM25-ranked note chunks fitting within char_budget."""
    res = retrieve_detailed(notes, " ".join(topics), char_budget=char_budget, top_k=max(top_k, len(topics) * 2))
    return str(res["context"]), {
        "total_chunks": int(res["total_chunks"]),
        "selected_chunks": int(res["selected_chunks"]),
    }


def assess_query_coverage(notes: str, question: str) -> dict[str, object]:
    """Check if a student's question has usable keywords and find matching note sections."""
    q_tokens = tokenize(question)
    chunks = chunk_notes(notes)
    if not q_tokens:
        return {
            "needs_clarification": True,
            "reason": "Your question has no searchable keywords.",
            "candidates": [],
        }
    if not chunks:
        return {"needs_clarification": False, "reason": "general", "candidates": []}
    index = BM25Index(chunks)
    ranked = index.search(question, top_k=5)
    matched_sections: list[str] = []
    for ch, sc in ranked:
        if sc > 0.5 and ch.section not in matched_sections:
            matched_sections.append(ch.section)
    return {"needs_clarification": False, "reason": "ok", "candidates": matched_sections[:3]}


def extractive_fallback_pack(subject: str, topics: list[str], context: str) -> str:
    """Deterministic fallback when a tiny/offline model fails formatting or errors."""
    lines = [
        f"_Model output unavailable or unformatted for {subject}; generated grounded extractive cards from your notes._",
        "",
        "## Flashcards",
    ]
    blocks = [b.strip() for b in context.split("\n\n") if b.strip()]
    count = 0
    for blk in blocks[:8]:
        blk_lines = [ln.strip() for ln in blk.splitlines() if ln.strip()]
        if len(blk_lines) < 2:
            continue
        header = blk_lines[0].strip("[]# ")
        body = " ".join(blk_lines[1:])[:280]
        lines.append(f"**Q:** What do your {subject} notes say about {header}?")
        lines.append(f"**A:** {body}")
        count += 1
    if count == 0:
        lines.append(f"**Q:** Topics to revise for {subject}")
        lines.append(f"**A:** {', '.join(topics)}")
    lines.extend(["", "## Quiz", f"_Review directly from your {subject} notes: {', '.join(topics)}._"])
    return "\n".join(lines)


def verify_pack_grounding(pack_md: str, notes_by_subject: dict[str, str]) -> dict[str, Any]:
    """Verify generated flashcards & MCQs share real content-token overlap with sanitised notes."""
    import packs as _packs

    parsed = _packs.parse_pack_markdown(pack_md)
    total_items = 0
    verified_items = 0
    per_subject: dict[str, dict[str, Any]] = {}

    for sub in parsed.get("subjects", []):
        sname = str(sub.get("subject", ""))
        notes = notes_by_subject.get(sname, "")
        note_tokens = set(tokenize(notes))
        items: list[str] = [f"{c.get('q', '')} {c.get('a', '')}" for c in (sub.get("flashcards") or [])]
        items += [
            f"{q.get('question', '')} {' '.join((q.get('options') or {}).values())}"
            for q in (sub.get("quiz") or [])
        ]
        sub_tot = len(items)
        sub_ok = 0
        sections_hit: list[str] = []
        note_chunks = chunk_notes(notes)
        for txt in items:
            toks = set(tokenize(txt))
            if not toks or not note_tokens:
                continue
            overlap = len(toks & note_tokens)
            # At least 2 shared non-stopword domain terms or 20% overlap confirms note grounding
            if overlap >= 2 or (overlap / max(1, len(toks))) >= 0.2:
                sub_ok += 1
                if note_chunks:
                    best = max(note_chunks, key=lambda c: len(toks & set(c.tokens)))
                    if best.section and best.section not in sections_hit:
                        sections_hit.append(best.section)
        total_items += sub_tot
        verified_items += sub_ok
        per_subject[sname] = {
            "verified": sub_ok,
            "total": sub_tot,
            "pct": round((sub_ok / sub_tot) * 100.0, 1) if sub_tot else 100.0,
            "matched_sections": sections_hit[:5],
        }

    pct = round((verified_items / total_items) * 100.0, 1) if total_items else 100.0
    return {
        "verified_items": verified_items,
        "total_items": total_items,
        "grounding_pct": pct,
        "per_subject": per_subject,
    }
