"""Test tools/record_approvals.py: dry run writes nothing; refusals; recorded approvals earn credit end to end."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import OTHER, SHA, make_root, row, run, write_sources  # noqa: E402

URL = "https://github.com/KritvaOS/kritvaos-community/actions/runs/1"


def write_map(r, commit=SHA, mode="OWN", flags=()):
    rows = [{"task_id": t, "workstream_id": "COMMUNITY", "mode": mode, "review_flags": list(flags),
             "evidence": {"commit": commit, "ci_run": 1, "result": "PASS", "url": URL}}
            for t in ("I2-001", "I2-002")]
    (r / "v2/tracking/evidence_map_proposal.json").write_text(json.dumps({"rows": rows, "unmapped": []}))


def tool(r, *args):
    return subprocess.run([sys.executable, str(r / "tools/record_approvals.py"), "--root", str(r), *args],
                          capture_output=True, text=True)


def ledger(r):
    return json.loads((r / "v2/tracking/approvals.json").read_text())["approvals"]


class RecordApprovals(unittest.TestCase):
    def test_dry_run_writes_nothing_and_approve_earns_credit(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            write_map(r)
            p = tool(r, "--tasks", "I2-001")
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("dry run", p.stdout)
            self.assertEqual(ledger(r), [])
            p = tool(r, "--tasks", "I2-001", "--approver", "Dinesh", "--reason", "checked criteria", "--approve")
            self.assertEqual(p.returncode, 0, p.stderr)
            rec = ledger(r)[0]
            self.assertEqual((rec["task_id"], rec["source_commit"], rec["acceptance"], rec["review_status"],
                              rec["baseline_version"], rec["source_repo"]),
                             ("I2-001", SHA, "PASS", "APPROVED", 1, "KritvaOS/kritvaos-community"))
            write_sources(r, "I2-001")
            self.assertEqual(run(r, "--sources-dir", str(r / "sources")).returncode, 0)
            x = row(r, "I2-001")
            self.assertTrue(x["credit"], x["credit_reason"])
            self.assertFalse(row(r, "I2-002")["credit"])

    def test_refusals(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            write_map(r)
            ok = ["--tasks", "I2-001", "--approve", "--reason", "x"]
            self.assertEqual(tool(r, *ok, "--approver", "Eve").returncode, 1)  # unauthorized
            self.assertEqual(tool(r, "--tasks", "I2-001", "--approve", "--approver", "Dinesh").returncode, 1)  # no reason
            self.assertEqual(tool(r, "--tasks", "I9-999").returncode, 1)  # not in the map
            self.assertEqual(ledger(r), [])
            self.assertEqual(tool(r, *ok, "--approver", "Dinesh").returncode, 0)
            self.assertEqual(tool(r, *ok, "--approver", "Dinesh").returncode, 1)  # duplicate PASS on same commit
            self.assertEqual(len(ledger(r)), 1)

    def test_draft_baseline_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d, approve=False)
            write_map(r)
            self.assertEqual(tool(r, "--tasks", "I2-001", "--approve", "--approver", "Dinesh", "--reason", "x").returncode, 1)

    def test_new_commit_supersedes_old_approval_and_prefix_selects(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            write_map(r)
            self.assertEqual(tool(r, "--prefix", "I2-", "--approve", "--approver", "Dinesh", "--reason", "x").returncode, 0)
            self.assertEqual([a["task_id"] for a in ledger(r)], ["I2-001", "I2-002"])
            write_map(r, commit=OTHER)
            p = tool(r, "--tasks", "I2-001", "--approve", "--approver", "Dinesh", "--reason", "re-reviewed")
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(ledger(r)[-1]["supersedes"], "A001")
            self.assertEqual(ledger(r)[-1]["approval_id"], "A003")

    def test_flags_are_shown_in_dry_run(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            write_map(r, mode="MILESTONE", flags=("MILESTONE_LEVEL_ACCEPTED_AS_OF_COMMIT",))
            p = tool(r, "--tasks", "I2-001")
            self.assertIn("MILESTONE_LEVEL_ACCEPTED_AS_OF_COMMIT", p.stdout)

    def peer(self, d, ids, name="peer.json", raw=None):
        p = Path(d) / name
        p.write_text(raw if raw is not None else json.dumps(
            {"approvals": [{"approval_id": i, "task_id": "X"} for i in ids]}))
        return str(p)

    def test_peer_ledger_raises_allocated_id(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            write_map(r)
            pf = self.peer(d, ["A001", "A785"])
            p = tool(r, "--tasks", "I2-001", "--approver", "Dinesh", "--reason", "x", "--approve",
                     "--peer-approvals", pf)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertNotIn("WARNING", p.stderr)
            self.assertEqual(ledger(r)[0]["approval_id"], "A786")

    def test_warns_without_peer_only_when_recording(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            write_map(r)
            p = tool(r, "--tasks", "I2-001")
            self.assertNotIn("WARNING", p.stderr)
            p = tool(r, "--tasks", "I2-001", "--approver", "Dinesh", "--reason", "x", "--approve")
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("uniqueness was not checked", p.stderr)
            self.assertEqual(ledger(r)[0]["approval_id"], "A001")

    def test_multiple_peers_and_relative_path_resolve_against_cwd(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            write_map(r)
            self.peer(d, ["A010"], "p1.json")
            self.peer(d, ["A900"], "p2.json")
            p = subprocess.run([sys.executable, str(r / "tools/record_approvals.py"), "--root", str(r),
                                "--tasks", "I2-001", "--approver", "Dinesh", "--reason", "x",
                                "--approve", "--peer-approvals", "p1.json", "--peer-approvals", "p2.json"],
                               capture_output=True, text=True, cwd=d)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(ledger(r)[0]["approval_id"], "A901")

    def test_bad_peer_is_refused_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            write_map(r)
            before = (r / "v2/tracking/approvals.json").read_bytes()
            args = ("--tasks", "I2-001", "--approver", "Dinesh", "--reason", "x", "--approve")
            for pf in (str(Path(d) / "missing.json"), self.peer(d, [], "m.json", raw="{not json"),
                       self.peer(d, [], "n.json", raw='{"approvals": 5}'),
                       self.peer(d, ["A001", "A001"], "dup.json"),
                       self.peer(d, ["A001", "B7"], "fmt.json"),
                       self.peer(d, [], "noid.json", raw='{"approvals": [{"task_id": "X"}]}')):
                p = tool(r, *args, "--peer-approvals", pf)
                self.assertEqual(p.returncode, 1, pf)
                self.assertIn("--peer-approvals", p.stderr)
            self.assertEqual((r / "v2/tracking/approvals.json").read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
