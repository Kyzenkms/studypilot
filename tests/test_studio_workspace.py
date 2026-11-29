"""Tests for Workspace File Upload/Archive, Context Scoping, Multi-Turn Chat Sessions & Detailed RAG."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from studypilot.config import RunConfig
from studypilot.rag import retrieve_detailed
from studypilot.runtime import StudyPilotEngine
from studypilot.storage import StudyStore
from tools import NoteError, Toolbox


class TestWorkspaceAndContextManagement(unittest.TestCase):
    def test_upload_archive_and_prune_without_deleting(self):
        tmp = Path(tempfile.mkdtemp())
        inbox = tmp / "inbox"
        out = tmp / "output"
        inbox.mkdir()
        box = Toolbox(inbox, out)

        # Reject unsafe filenames
        with self.assertRaises(NoteError):
            box.save_inbox_file(".hidden.md", b"hi")
        with self.assertRaises(NoteError):
            box.save_inbox_file("STOP", b"STOP")

        # Save legitimate note (path-traversal prefix stripped to basename safely inside inbox)
        saved = box.save_inbox_file("../../bio-notes.md", b"# Cells\nMitochondria generate ATP via oxidative phosphorylation.\n")
        self.assertEqual(saved.parent, inbox.resolve())
        self.assertEqual(saved.name, "bio-notes.md")

        cfg = RunConfig(inbox=inbox, output=out, exam_date="2026-12-15", no_pack=True)
        self.assertEqual(StudyPilotEngine(cfg).run_once(), 0)

        store = StudyStore(out / "studypilot.db")
        files = store.list_ingested_files()
        self.assertEqual(len(files), 1)
        self.assertIn("Mitochondria", files[0]["clean_preview"])

        # Archiving moves to .archived/ (never deletes!) and prunes on next run
        archived = box.archive_inbox_file("bio-notes.md")
        self.assertTrue(archived.exists())
        self.assertIn(".archived", str(archived))
        self.assertEqual(len(box.list_inbox()), 0)

        StudyPilotEngine(cfg).run_once()
        self.assertEqual(len(store.list_ingested_files()), 0)

    def test_multiturn_chat_sessions_and_scoped_detailed_rag(self):
        tmp = Path(tempfile.mkdtemp())
        inbox = tmp / "inbox"
        out = tmp / "output"
        inbox.mkdir()
        (inbox / "bio.md").write_text("# Photosynthesis\nChloroplasts convert light into chemical energy (ATP).\n", encoding="utf-8")
        (inbox / "hist.md").write_text("# Silk Road\nAncient trade network linking East Asia and the Mediterranean.\n", encoding="utf-8")

        cfg = RunConfig(inbox=inbox, output=out, exam_date="2026-12-15", no_pack=True)
        StudyPilotEngine(cfg).run_once()

        store = StudyStore(out / "studypilot.db")
        bio_only = store.get_all_clean_notes(subject="BIO")
        self.assertIn("Chloroplasts", bio_only)
        self.assertNotIn("Silk Road", bio_only)

        det = retrieve_detailed(bio_only, "light energy ATP", char_budget=2500)
        self.assertGreaterEqual(det["selected_chunks"], 1)
        self.assertLessEqual(det["used_chars"], 2500)
        self.assertIn("Photosynthesis", [c["section"] for c in det["chunks"]])

        sess = store.create_chat_session(subject_filter="BIO", mode="strict")
        store.add_chat_message(sess["id"], "user", "Explain chloroplasts")
        store.add_chat_message(sess["id"], "assistant", "Chloroplasts convert light into ATP.", sources=det["chunks"])
        msgs = store.get_chat_messages(sess["id"])
        self.assertEqual(len(msgs), 2)
        self.assertIn("Photosynthesis", [s["section"] for s in msgs[1]["sources"]])

    def test_smart_subject_inference_merges_units_and_content_aliases(self):
        import planner
        docs = {
            "biology-unit1.md": "# Cell Structure\nMitochondria produce ATP.",
            "biology-unit2.md": "# Mitosis\nProphase, metaphase, anaphase, telophase.",
            "ep-cae1.md": "# Engineering Physics (EP) — Notes\nLasers use population inversion.",
            "scan-extra.txt": "My revision notes — Engineering Physics, Unit 2: Semiconductor Laser\nP-N junction.",
            "quiz-sheet.txt": "Subject: Biology\nDNA replication uses helicase.",
        }
        inferred = planner.infer_subjects(docs)
        self.assertEqual(inferred["biology-unit1.md"], "Biology")
        self.assertEqual(inferred["biology-unit2.md"], "Biology")
        self.assertEqual(inferred["quiz-sheet.txt"], "Biology")
        self.assertEqual(inferred["ep-cae1.md"], "EP")
        self.assertEqual(inferred["scan-extra.txt"], "EP")

    def test_per_subject_quiz_submission_memory_and_ai_catchup(self):
        import json
        import socket
        import threading
        import time
        import urllib.request
        from unittest.mock import patch
        from studypilot.dashboard import serve_dashboard
        from tools import Toolbox

        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]

        tmp = Path(tempfile.mkdtemp())
        inbox = tmp / "inbox"
        out = tmp / "output"
        inbox.mkdir()
        (inbox / "ep.md").write_text(
            "# Engineering Physics (EP)\n"
            "## Lasers and Stimulated Emission\n"
            "Stimulated emission requires population inversion and optical resonators to amplify coherent photons.\n",
            encoding="utf-8",
        )
        (inbox / "las.md").write_text(
            "# Linear Algebra and Statistics (LAS)\n"
            "## Matrices and Determinants\n"
            "The trace of an identity matrix Identity(n) equals n, and determinants measure volume scaling.\n",
            encoding="utf-8",
        )
        packs_dir = out / "packs"
        packs_dir.mkdir(parents=True)
        (packs_dir / "2026-11-29.md").write_text(
            "# Revision pack - 2026-11-29\n\n"
            "# EP\n\n## Quiz\n1. Laser emission?\nA) Spontaneous\nB) Stimulated\nC) Absorption\nD) Heat\n[answer: B]\n\n"
            "# LAS\n\n## Quiz\n1. Identity matrix trace?\nA) 0\nB) 1\nC) n\nD) -1\n[answer: C]\n",
            encoding="utf-8",
        )
        cfg = RunConfig(inbox=inbox, output=out, exam_date="2026-12-10", watch=False, serve=True, port=port, no_pack=True)
        StudyPilotEngine(cfg).run_once()
        threading.Thread(target=serve_dashboard, args=(cfg,), daemon=True).start()
        base = f"http://127.0.0.1:{port}"
        for _ in range(25):
            try:
                with urllib.request.urlopen(base + "/api/pack", timeout=3):
                    break
            except Exception:
                time.sleep(0.1)

        # Submit ONLY EP quiz -> LAS must stay unsubmitted/pending
        req = urllib.request.Request(
            base + "/api/quiz/submit",
            data=json.dumps({"file": "2026-11-29.md", "subject": "EP", "answers": {"0": "B"}}).encode(),
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=5) as r:
            sub_res = json.loads(r.read().decode())
        self.assertEqual(sub_res["updated_subjects"], ["EP"])
        self.assertIn("EP", sub_res["subject_status"])
        self.assertNotIn("LAS", sub_res["subject_status"])
        self.assertEqual(sub_res["subject_status"]["EP"]["answers"]["0"], "B")

        # Verify catchup knows EP is submitted and LAS is pending
        with patch.object(Toolbox, "call_model", return_value="Review LAS Matrices before attempting the LAS quiz."):
            c_req = urllib.request.Request(
                base + "/api/quiz/catchup",
                data=json.dumps({"file": "2026-11-29.md"}).encode(),
                method="POST",
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(c_req, timeout=5) as cr:
                c_res = json.loads(cr.read().decode())
        self.assertEqual(c_res["pending"], ["LAS"])
        self.assertTrue(c_res["submitted"][0].startswith("EP"))
        self.assertIn("LAS", c_res["catchup_md"])

        # Verify bundled visual assets serve safely and directory traversal is blocked
        with urllib.request.urlopen(base + "/assets/diagrams/diagram.js", timeout=5) as ar:
            self.assertEqual(ar.status, 200)
            self.assertIn("javascript", ar.headers.get("Content-Type", ""))
        with urllib.request.urlopen(base + "/assets/icons/gemini.svg", timeout=5) as ir:
            self.assertEqual(ir.status, 200)
            self.assertIn("svg", ir.headers.get("Content-Type", ""))
        for bad in ("/assets/../config.py", "/assets/%2e%2e/agent.py", "/assets/nonexistent.svg"):
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(base + bad, timeout=5)
            self.assertIn(ctx.exception.code, (403, 404))

        # Test study flags ("mark question for study"), focus timer session, and review rhythm rating
        f_req = urllib.request.Request(
            base + "/api/study/flag",
            data=json.dumps({"item_key": "q:EP:0", "subject": "EP", "kind": "question", "title": "Laser emission mechanism"}).encode(),
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(f_req, timeout=5) as fr:
            f_res = json.loads(fr.read().decode())
        self.assertTrue(f_res["flagged"])
        self.assertEqual(len(f_res["flags"]), 1)

        with patch.object(Toolbox, "call_model", return_value="Coached on EP marked question") as m_call:
            c_req2 = urllib.request.Request(
                base + "/api/quiz/catchup",
                data=json.dumps({"file": "2026-11-29.md"}).encode(),
                method="POST",
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(c_req2, timeout=5) as cr2:
                c_res2 = json.loads(cr2.read().decode())
        self.assertEqual(c_res2["flagged_count"], 1)
        self.assertIn("MARKED NEED HELP - EP", m_call.call_args[0][0])

        s_req = urllib.request.Request(
            base + "/api/study/session",
            data=json.dumps({"subject": "EP", "minutes": 25}).encode(),
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(s_req, timeout=5) as sr:
            s_res = json.loads(sr.read().decode())
        self.assertEqual(s_res["study_sessions"]["total_minutes"], 25)

        m_req = urllib.request.Request(
            base + "/api/mastery/review",
            data=json.dumps({"subject": "EP", "topic": "Stimulated emission", "quality": 5}).encode(),
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(m_req, timeout=5) as mr:
            m_res = json.loads(mr.read().decode())
        self.assertTrue(m_res["ok"])
        self.assertGreaterEqual(m_res["item"]["interval_days"], 1)

        # Test topic checklist toggle + RAG preview hint + Ask AI full progress memory
        t_req = urllib.request.Request(
            base + "/api/plan/toggle-topic",
            data=json.dumps({"date": "2026-11-29", "item": "EP: Stimulated emission", "subject": "EP", "topic": "Stimulated emission"}).encode(),
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(t_req, timeout=5) as tr:
            t_res = json.loads(tr.read().decode())
        self.assertTrue(t_res["ok"])
        self.assertTrue(t_res["checked"])

        with urllib.request.urlopen(base + "/api/rag/preview?subject=EP&topic=emission", timeout=5) as pr:
            p_res = json.loads(pr.read().decode())
        self.assertIn("Stimulated", p_res["snippet"])

        with patch.object(Toolbox, "call_model", return_value="Your EP score is 100%, LAS is pending.") as chat_call:
            ch_req = urllib.request.Request(
                base + "/api/chat",
                data=json.dumps({"question": "How am I doing on my quizzes and what should I study next?"}).encode(),
                method="POST",
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(ch_req, timeout=5) as chr_res:
                chat_out = json.loads(chr_res.read().decode())
        self.assertIn("EP score", chat_out["answer"])
        prompt_sent = chat_call.call_args[0][0]
        self.assertIn("EP: 1/1 (100.0%)", prompt_sent)
        self.assertIn("pending=[LAS]", prompt_sent)
        self.assertIn("25 min", prompt_sent)
        self.assertIn("Laser emission mechanism", prompt_sent)


if __name__ == "__main__":
    unittest.main()
