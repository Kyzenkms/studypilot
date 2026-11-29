"""Tests for StudyPilot independent verifier, tamper proof, grounding verification & $0 replay challenge."""
from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path

from studypilot.rag import verify_pack_grounding
from studypilot.storage import StudyStore
from studypilot.verify import run_benchmark_suite, run_judge_challenge, tamper_check_demo, verify_workspace_output


class TestVerifierAndReplay(unittest.TestCase):
    def test_grounding_verification_flags_ungrounded_pack(self):
        notes = {
            "EP": "# Engineering Physics\nStimulated emission amplifies coherent laser photons via population inversion.",
        }
        grounded_pack = (
            "# Revision pack - 2026-11-29\n\n# EP\n\n## Flashcards\n"
            "**Q:** How does laser emission amplify photons?\n"
            "**A:** Stimulated emission requires population inversion for coherent amplification.\n"
        )
        res_ok = verify_pack_grounding(grounded_pack, notes)
        self.assertEqual(res_ok["grounding_pct"], 100.0)

        hallucinated_pack = (
            "# Revision pack - 2026-11-29\n\n# EP\n\n## Flashcards\n"
            "**Q:** What culinary spice did Medieval sailors trade?\n"
            "**A:** Saffron nutmeg cinnamon cloves peppercorn ginger.\n"
        )
        res_bad = verify_pack_grounding(hallucinated_pack, notes)
        self.assertEqual(res_bad["grounding_pct"], 0.0)

    def test_judge_challenge_succeeds_zero_key(self):
        tmp = Path(tempfile.mkdtemp()) / "proof"
        old_gemini = os.environ.pop("GEMINI_API_KEY", None)
        old_model = os.environ.pop("MODEL_API_KEY", None)
        try:
            code = run_judge_challenge(tmp)
        finally:
            if old_gemini is not None:
                os.environ["GEMINI_API_KEY"] = old_gemini
            if old_model is not None:
                os.environ["MODEL_API_KEY"] = old_model

        self.assertEqual(code, 0)
        self.assertTrue((tmp / "PROOF.md").exists())
        proof_txt = (tmp / "PROOF.md").read_text(encoding="utf-8")
        self.assertIn("VERIFIED", proof_txt)
        self.assertIn("tamper:1-byte-mutation-caught", proof_txt)

        # Independently run verifier over challenge output
        ver = verify_workspace_output(
            tmp / "output",
            exam_dates="IKS=2026-12-07,LAS=2026-12-09,PPS=2026-12-11,FDA=2026-12-13,EP=2026-12-15,ICDE=2026-12-17,CFT=2026-12-19",
        )
        self.assertTrue(ver["ok"])
        self.assertEqual(ver["verdict"], "VERIFIED")
        self.assertTrue((tmp / "output" / "anki-deck.csv").exists())
        g_check = next(c for c in ver["checks"] if c["name"] == "rag:grounding-verified")
        self.assertIn("items grounded", g_check["detail"])

    def test_tamper_detection_catches_one_byte_edit(self):
        tmp = Path(tempfile.mkdtemp())
        from trace import Trace

        t = Trace(tmp / "trace.jsonl")
        t.log("run_start", step=1)
        t.log("plan_built", subjects=["EP", "LAS"])
        res = tamper_check_demo(tmp / "trace.jsonl")
        self.assertTrue(res["ok"])
        self.assertTrue(res["original_valid"])
        self.assertTrue(res["tamper_caught"])

    def test_twelve_scenario_benchmark_passes_zero_key(self):
        tmp_rep = Path(tempfile.mkdtemp()) / "BENCHMARK.md"
        res = run_benchmark_suite(write_report=True, report_path=tmp_rep)
        self.assertTrue(res["ok"], f"Benchmark failed: {[r for r in res['results'] if not r['ok']]}")
        self.assertEqual(res["passed"], 12)
        self.assertEqual(res["total"], 12)
        self.assertTrue(tmp_rep.exists())

    def test_reconcile_interrupted_runs_marks_stale_running(self):
        tmp = Path(tempfile.mkdtemp())
        st = StudyStore(tmp / "studypilot.db")
        st.start_run("aborted_1")
        recovered = st.reconcile_interrupted_runs()
        self.assertEqual(recovered, ["aborted_1"])
        self.assertEqual(st.recent_runs(1)[0]["status"], "interrupted_recovered")


if __name__ == "__main__":
    unittest.main()
