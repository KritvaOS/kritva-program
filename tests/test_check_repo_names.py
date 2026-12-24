"""Tests for tools/check_repo_names.py (audit finding KCI-X-18)."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import check_repo_names as C  # noqa: E402

OLD = C.OLD


class TestFindings(unittest.TestCase):
    def test_the_new_name_passes(self):
        self.assertEqual(C.findings({"README.md": "see KritvaOS/kritva-enterprise-program"}), [])

    def test_the_old_name_is_reported_with_its_line(self):
        self.assertEqual(C.findings({"README.md": "a\nsee KritvaOS/%s\n" % OLD}),
                         [("README.md", 2, "see KritvaOS/%s" % OLD)])

    def test_records_keep_the_old_name(self):
        files = {"v2/DECISIONS.md": OLD, "v2/planning/decisions.json": OLD, "v2/reviews/r.md": OLD,
                 "sources/X.json": OLD, "tests/test_x.py": OLD}
        self.assertEqual(C.findings(files), [])


class TestMain(unittest.TestCase):
    def repo(self, readme):
        d = Path(tempfile.mkdtemp())
        (d / "README.md").write_text(readme, encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(d)], check=True)
        subprocess.run(["git", "-C", str(d), "add", "README.md"], check=True)
        return d

    def test_exit_0_when_clean(self):
        self.assertEqual(C.main(["--root", str(self.repo("kritva-enterprise-program"))]), 0)

    def test_exit_1_on_the_old_name(self):
        self.assertEqual(C.main(["--root", str(self.repo(OLD))]), 1)

    def test_exit_2_outside_a_repository(self):
        self.assertEqual(C.main(["--root", tempfile.mkdtemp()]), 2)


if __name__ == "__main__":
    unittest.main()
