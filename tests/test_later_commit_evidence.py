"""Later-commit evidence is computed from the commits and labelled in both views (audit finding KCI-PROG-07).

A credited task whose CI run tested another commit than the task's own commit rests on later-commit evidence. The
relation comes from comparing tested_commit with task_commit, never from the evidence class alone: a MILESTONE row
can name the task's own commit and an OWN row can name a later one."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import OTHER, SHA, make_root, row  # noqa: E402
from test_run_verification import gh_map, go, setup  # noqa: E402


def build(d, mode="MILESTONE", task_commit=OTHER, mapped=True):
    r = make_root(d)
    setup(r, mode=mode)
    rows = [{"task_id": "I2-001", "mode": mode, "task_commit": task_commit, "evidence": {"commit": SHA}}] if mapped else []
    (r / "v2/tracking/evidence_map_proposal.json").write_text(json.dumps({"rows": rows}))
    p = go(r, gh_map(), "--verify-runs")
    assert p.returncode == 0, p.stderr
    view = (r / "v2/tracking/STATUS_VIEW.md").read_text()
    detail = (r / "v2/tracking/STATUS_DETAIL.md").read_text()
    task_line = next(x for x in detail.splitlines() if x.startswith("| I2-001 |"))
    return row(r, "I2-001"), view, detail, task_line


class LaterCommitEvidence(unittest.TestCase):
    def test_milestone_run_on_a_later_commit_is_labelled(self):
        with tempfile.TemporaryDirectory() as d:
            x, view, detail, task_line = build(d, "MILESTONE")
            self.assertTrue(x["credit"])
            self.assertEqual(x["evidence_commit"], "LATER_COMMIT")
            self.assertIn("1 of 1 credited task(s) rest on later-commit evidence", view)
            self.assertIn("Later-commit evidence: 1 of 1 credited task(s)", detail)
            self.assertIn("LATER COMMIT", task_line)

    def test_own_class_run_on_a_later_commit_is_labelled_too(self):
        with tempfile.TemporaryDirectory() as d:
            x, view, detail, task_line = build(d, "OWN")
            self.assertEqual(x["evidence_class"], "OWN")
            self.assertEqual(x["evidence_commit"], "LATER_COMMIT")
            self.assertIn("1 of 1 credited task(s) rest on later-commit evidence", view)
            self.assertIn("Later-commit evidence: 1 of 1 credited task(s)", detail)
            self.assertIn("LATER COMMIT", task_line)

    def test_milestone_run_on_the_task_commit_is_not_later(self):
        with tempfile.TemporaryDirectory() as d:
            x, view, detail, task_line = build(d, "MILESTONE", task_commit=SHA)
            self.assertEqual(x["evidence_commit"], "TASK_COMMIT")
            self.assertIn("0 of 1 credited task(s) rest on later-commit evidence", view)
            self.assertIn("Later-commit evidence: 0 of 1 credited task(s)", detail)
            self.assertNotIn("LATER COMMIT", task_line)
            self.assertIn("task commit", task_line)

    def test_abbreviated_task_commit_matches_the_full_tested_commit(self):
        with tempfile.TemporaryDirectory() as d:
            x, _, _, _ = build(d, "OWN", task_commit=SHA[:9])
            self.assertEqual(x["evidence_commit"], "TASK_COMMIT")

    def test_unrecorded_task_commit_is_reported_as_unknown(self):
        with tempfile.TemporaryDirectory() as d:
            x, view, detail, task_line = build(d, mapped=False)
            self.assertEqual(x["evidence_class"], "UNSPECIFIED")
            self.assertEqual(x["evidence_commit"], "NOT_RECORDED")
            self.assertIn("1 with no task commit recorded", view)
            self.assertIn("1 with no task commit recorded", detail)
            self.assertNotIn("LATER COMMIT", task_line)


if __name__ == "__main__":
    unittest.main()
