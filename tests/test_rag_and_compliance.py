"""Tests for BM25 RAG (small/dumb model support) and Agentware compliance check."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import packs
from studypilot.compliance import run_compliance_check
from studypilot.rag import retrieve_context
from tools import Toolbox
from trace import Trace


class TestBM25RagForSmallModels(unittest.TestCase):
    def test_retrieve_context_selects_relevant_chunks_within_budget(self):
        notes = (
            "# Unrelated History\n" + ("Ancient pottery and trade routes. " * 40) + "\n\n"
            "# Dijkstra Shortest Path\nDijkstra uses a min-priority queue to relax weighted edges.\n\n"
            "# Unrelated Biology\n" + ("Photosynthesis converts sunlight into glucose. " * 40)
        )
        ctx, meta = retrieve_context(notes, ["Dijkstra Shortest Path"], char_budget=500)
        self.assertLessEqual(len(ctx), 500)
        self.assertIn("min-priority queue", ctx)
        self.assertGreater(meta["total_chunks"], 1)

    def test_dumb_model_unformatted_output_triggers_extractive_fallback(self):
        tmp = Path(tempfile.mkdtemp())
        inbox = tmp / "inbox"
        out = tmp / "output"
        inbox.mkdir()
        box = Toolbox(inbox, out)
        trace = Trace(out / "trace.jsonl")
        day = {"date": "2026-11-28", "items": ["DSA: Dijkstra"]}
        notes = {"DSA": "# Dijkstra\nRelaxes edges using a min-heap in O(E log V)."}
        with patch.object(box, "call_model", return_value="sorry i am a small model i forgot format"):
            md, stats = packs.build_pack(box, trace, day, notes)
        self.assertEqual(stats["rag_fallbacks"], 1)
        self.assertIn("**Q:**", md)
        self.assertIn("min-heap", md)


class TestAgentwareCompliance(unittest.TestCase):
    def test_repo_passes_compliance_audit(self):
        root = Path(__file__).resolve().parent.parent
        self.assertEqual(run_compliance_check(root), 0)


if __name__ == "__main__":
    unittest.main()
