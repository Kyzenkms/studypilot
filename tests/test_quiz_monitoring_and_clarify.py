"""Tests for RAG clarification prompts and quiz monitoring analytics."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from studypilot.rag import assess_query_coverage
from studypilot.storage import StudyStore


class TestClarificationAndQuizMonitoring(unittest.TestCase):
    def test_assess_query_coverage_flags_thin_and_ambiguous_queries(self):
        notes = (
            "# IKS Unit 1\nVedic mathematics covers sutras for arithmetic.\n\n"
            "# LAS Unit 1\nMatrix rank and Gaussian elimination.\n\n"
            "# PPS Unit 1\nFlowcharts and pseudocode for loops.\n\n"
            "# EP Lasers\nStimulated emission amplifies coherent laser photons via population inversion.\n"
        )
        thin = assess_query_coverage(notes, "quantum chromodynamics")
        self.assertTrue(thin["needs_clarification"])

        ambig = assess_query_coverage(notes, "Unit 1")
        self.assertTrue(ambig["needs_clarification"])
        self.assertGreaterEqual(len(ambig["candidates"]), 2)

        clear = assess_query_coverage(notes, "Explain stimulated emission in lasers")
        self.assertFalse(clear["needs_clarification"])

    def test_quiz_monitoring_records_attempts_and_averages(self):
        tmp = Path(tempfile.mkdtemp())
        store = StudyStore(tmp / "studypilot.db")
        store.record_quiz_attempt("2026-11-28.md", "EP", 4, 5)
        store.record_quiz_attempt("2026-11-28.md", "CFT", 5, 5)
        summary = store.quiz_summary()
        self.assertEqual(summary["attempts"], 2)
        self.assertEqual(summary["avg_pct"], 90.0)
        self.assertEqual(summary["recent"][0]["subject"], "CFT")


if __name__ == "__main__":
    unittest.main()
