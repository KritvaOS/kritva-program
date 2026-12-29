"""Tests for tools/check_kept_documents.py (audit finding KCI-PROG-04)."""
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import check_kept_documents as C  # noqa: E402


def repo(files):
    d = Path(tempfile.mkdtemp())
    (d / "v2").mkdir()
    for name, text in files.items():
        (d / "v2" / name).write_text(text, encoding="utf-8")
    return d


class TestProblems(unittest.TestCase):
    def test_a_clean_document_passes(self):
        self.assertEqual(C.problems("A.md", "# A\n\n**Status:** DRAFT\n\nText.\n"), [])

    def test_skeleton_and_tbd_are_reported(self):
        text = "# A\n\n**Status:** SKELETON\n\n| x | TBD |\n"
        self.assertEqual(C.problems("A.md", text), ["says SKELETON and TBD"])

    def test_template_status_is_reported(self):
        self.assertEqual(C.problems("A.md", "**Status:** TEMPLATE, not filled\n"), ["status is TEMPLATE"])

    def test_a_retired_document_is_skipped(self):
        text = "**Status:** RETIRED. Retired by D-245.\n**Status before retirement:** SKELETON\n| TBD |\n"
        self.assertEqual(C.problems("A.md", text), [])

    def test_tbd_inside_a_word_is_not_a_marker(self):
        self.assertEqual(C.problems("A.md", "**Status:** DRAFT\nTBDX and XTBD\n"), [])


class TestMain(unittest.TestCase):
    def test_exit_0_when_clean(self):
        self.assertEqual(C.main(["--root", str(repo({"A.md": "**Status:** DRAFT\n"}))]), 0)

    def test_exit_1_on_a_kept_skeleton(self):
        self.assertEqual(C.main(["--root", str(repo({"A.md": "**Status:** SKELETON\n"}))]), 1)

    def test_known_documents_do_not_fail(self):
        with mock.patch.dict(C.KNOWN, {"K.md": "reason"}):
            self.assertEqual(C.main(["--root", str(repo({"K.md": "**Status:** DRAFT\n| TBD |\n"}))]), 0)

    def test_known_list_is_empty(self):
        self.assertEqual(C.KNOWN, {})

    def test_retired_workstream_status_is_skipped(self):
        text = "**Status:** RETIRED. Retired by D-248.\n**Status before retirement:** DRAFT\n| TBD |\n"
        self.assertEqual(C.main(["--root", str(repo({"WORKSTREAM_STATUS.md": text}))]), 0)

    def test_files_below_v2_are_not_checked(self):
        d = repo({"A.md": "**Status:** DRAFT\n"})
        (d / "v2" / "sub").mkdir()
        (d / "v2" / "sub" / "B.md").write_text("TBD\n", encoding="utf-8")
        self.assertEqual(C.main(["--root", str(d)]), 0)

    def test_the_decision_log_is_a_record(self):
        self.assertEqual(C.main(["--root", str(repo({"DECISIONS.md": "| D-1 | retire the SKELETON, TBD |\n"}))]), 0)

    def test_exit_2_without_v2(self):
        self.assertEqual(C.main(["--root", tempfile.mkdtemp()]), 2)


if __name__ == "__main__":
    unittest.main()
