"""A report may list PLANNING_ONLY inventory tasks that are not in the baseline; anything else is still rejected."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import consolidate_status as cs  # noqa: E402

DOC = {"schema_version": "2.0", "workstream_id": "W", "repo": "KritvaOS/w",
       "source": {"branch": None, "commit": "a" * 40, "tag": None}, "updated_at": "2027-01-01T00:00:00Z",
       "tasks": [{"task_id": "W-001", "execution": "NOT_STARTED", "git_sync": "NOT_COMMITTED",
                  "readiness": "PLANNABLE", "evidence": []}]}
REG = {"W": {"id": "W", "repo": "KritvaOS/w"}}
BASE = {"OTHER-001": {"id": "OTHER-001", "workstream_id": "X"}}


class PlanningOnlyReport(unittest.TestCase):
    def test_listed_task_is_accepted_and_unlisted_is_not(self):
        self.assertEqual(cs.validate_report(DOC, REG, BASE, {"W": {"W-001"}}), [])
        for planned in (None, {"W": {"W-002"}}, {"X": {"W-001"}}):
            self.assertIn("task_id not in approved baseline", cs.validate_report(DOC, REG, BASE, planned)[0])

    def test_only_registered_planning_only_groups_without_credit_count(self):
        ok = {"workstream_id": "W", "mapping_status": "REGISTERED", "classification": "PLANNING_ONLY",
              "credit_eligible": False, "tasks": [{"task_id": "W-001"}]}
        groups = [ok] + [{**ok, "workstream_id": f"N{i}", **bad} for i, bad in enumerate(
            ({"mapping_status": "PROPOSED"}, {"classification": "BASELINE"}, {"credit_eligible": True}))]
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / cs.TRACK).mkdir(parents=True)
            (Path(d) / cs.TRACK / "planning_inventory.json").write_text(json.dumps({"groups": groups}))
            self.assertEqual(cs.planning_only_tasks(d), {"W": {"W-001"}})


if __name__ == "__main__":
    unittest.main()
