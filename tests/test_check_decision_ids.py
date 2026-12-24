"""Tests for tools/check_decision_ids.py (audit finding KCI-PROG-02)."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import check_decision_ids as C  # noqa: E402

LOG = """# Decisions

| ID | Decision |
|---|---|
| D-002 | A recorded decision |
| D-010 | Another one |

Decisions D-001, D-004..D-006 and D-008 concern private records and are kept in the private program record.
"""


class TestParsing(unittest.TestCase):
    def test_rows_are_the_table_lines(self):
        self.assertEqual(C.rows(LOG), {"D-002", "D-010"})

    def test_withheld_reads_single_ids_and_ranges(self):
        self.assertEqual(C.withheld(LOG), {"D-001", "D-004", "D-005", "D-006", "D-008"})

    def test_no_withheld_sentence_is_an_error(self):
        with self.assertRaises(ValueError):
            C.dangling("| D-002 | x |\n", {"README.md": "D-002"})

    def test_a_backwards_range_is_an_error(self):
        with self.assertRaises(ValueError):
            C.withheld("Decisions D-009..D-003 concern private records.")


class TestDangling(unittest.TestCase):
    def test_rows_and_withheld_ids_are_accounted_for(self):
        files = {"README.md": "see D-002 and D-005", "AGENTS.md": "D-001 and D-010"}
        self.assertEqual(C.dangling(LOG, files), [])

    def test_an_id_with_no_row_is_reported_with_its_files(self):
        files = {"README.md": "D-002 and D-003", "v2/x.md": "D-003"}
        self.assertEqual(C.dangling(LOG, files), [("D-003", ["README.md", "v2/x.md"])])

    def test_an_id_cited_only_under_tests_is_a_placeholder(self):
        self.assertEqual(C.dangling(LOG, {"tests/test_x.py": "D-999"}), [])

    def test_a_placeholder_cited_outside_tests_is_reported(self):
        files = {"tests/test_x.py": "D-999", "README.md": "D-999"}
        self.assertEqual(C.dangling(LOG, files), [("D-999", ["README.md", "tests/test_x.py"])])

    def test_ids_are_normalised_to_three_digits(self):
        self.assertEqual(C.dangling(LOG, {"a.md": "D-0002"}), [])


class TestMain(unittest.TestCase):
    def repo(self, readme):
        d = Path(tempfile.mkdtemp())
        (d / "v2").mkdir()
        (d / "v2" / "DECISIONS.md").write_text(LOG, encoding="utf-8")
        (d / "README.md").write_text(readme, encoding="utf-8")
        (d / "untracked.md").write_text("D-777", encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(d)], check=True)
        subprocess.run(["git", "-C", str(d), "add", "v2/DECISIONS.md", "README.md"], check=True)
        return d

    def test_exit_0_when_clean_and_untracked_files_are_ignored(self):
        self.assertEqual(C.main(["--root", str(self.repo("D-002"))]), 0)

    def test_exit_1_on_a_dangling_id(self):
        self.assertEqual(C.main(["--root", str(self.repo("D-003"))]), 1)

    def test_exit_2_without_a_decision_log(self):
        self.assertEqual(C.main(["--root", tempfile.mkdtemp()]), 2)


if __name__ == "__main__":
    unittest.main()
