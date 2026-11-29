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


if __name__ == "__main__":
    unittest.main()
