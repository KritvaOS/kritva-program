"""Gate closure ledger: closing lifts the gate block (and nothing else), refusals, re-opening, tool behaviour."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import GOOD, OTHER, SHA, make_root, row, run, write_sources  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import consolidate_status as cs  # noqa: E402

GATE = "GATE-KOS-I3-SAFETY"
ARGS = ["--gates", GATE, "--closer", "Dinesh", "--evidence-commit", SHA, "--reviewer-name", "Dinesh",
        "--reviewer-role", "owner", "--findings", "none provided to Claude", "--limitations", "not independently verified",
        "--reason", "owner says review done"]


def tool(r, *args):
    return subprocess.run([sys.executable, str(r / "tools/record_gate_closure.py"), "--root", str(r), *args],
                          capture_output=True, text=True)


def approved_i3(r):
    write_sources(r, "I3-001", GOOD)
    ap = {"approval_id": "A1", "task_id": "I3-001", "baseline_version": 1, "source_repo": "KritvaOS/kritvaos-community",
          "source_commit": SHA, "review_status": "APPROVED", "acceptance": "PASS", "approver": "Dinesh",
          "approved_at": "2026-10-11T12:00:00Z", "evidence_refs": ["x"], "rationale": "r"}
    (r / "v2/tracking/approvals.json").write_text(json.dumps({"authorized_approvers": ["Dinesh"], "approvals": [ap]}))


def ledger(r):
    return json.loads((r / "v2/tracking/gate_closures.json").read_text())["closures"]


def consolidate(r):
    return run(r, "--sources-dir", str(r / "sources"))


class GateClosures(unittest.TestCase):
    def test_open_gate_blocks_then_closure_lifts_it_and_reopening_blocks_again(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            approved_i3(r)
            self.assertEqual(consolidate(r).returncode, 0)
            self.assertFalse(row(r, "I3-001")["credit"])
            self.assertIn(GATE, row(r, "I3-001")["credit_reason"])
            self.assertEqual(tool(r, *ARGS).returncode, 1 if False else 0)  # dry run
            self.assertFalse((r / "v2/tracking/gate_closures.json").exists())
            p = tool(r, *ARGS, "--approve")
            self.assertEqual(p.returncode, 0, p.stderr)
            rec = ledger(r)[0]
            self.assertEqual((rec["disposition"], rec["evidence_commit"], rec["closed_by"]), ("CLOSED", SHA, "Dinesh"))
            self.assertEqual(rec["scope_reviewed"]["milestone_ids"], ["KOS-I3"])
            self.assertEqual(consolidate(r).returncode, 0)
            x = row(r, "I3-001")
            self.assertTrue(x["credit"], x["credit_reason"])
            view = (r / "v2/tracking/STATUS_VIEW.md").read_text() + (r / "v2/tracking/STATUS_DETAIL.md").read_text()
            self.assertIn("C001", view)
            # the other safety gate is untouched: I4 tasks stay blocked
            gates = {g["gate_id"]: g["status"] for g in json.loads((r / "v2/tracking/consolidated_status.json").read_text())["gates"]}
            self.assertEqual((gates[GATE], gates["GATE-KOS-I4-SAFETY"]), ("CLOSED", "OPEN"))
            # re-open
            p = tool(r, "--gates", GATE, "--closer", "Dinesh", "--reviewer-name", "Dinesh", "--reviewer-role", "owner",
                     "--findings", "found an issue", "--limitations", "none", "--reason", "defect found", "--reopen", "--approve")
            self.assertEqual(p.returncode, 0, p.stderr)
            consolidate(r)
            self.assertFalse(row(r, "I3-001")["credit"])

    def test_closure_does_not_create_credit_without_an_approval(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            write_sources(r, "I3-001", GOOD)
            self.assertEqual(tool(r, *ARGS, "--approve").returncode, 0)
            consolidate(r)
            self.assertFalse(row(r, "I3-001")["credit"])
            self.assertIn("no central approval", row(r, "I3-001")["credit_reason"])

    def test_tool_refusals(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            self.assertEqual(tool(r, "--gates", "GATE-NOPE", "--evidence-commit", SHA).returncode, 1)
            self.assertEqual(tool(r, "--gates", GATE, "--evidence-commit", "abc").returncode, 1)  # short sha
            bad = [a for a in ARGS]
            bad[bad.index("Dinesh")] = "Eve"
            self.assertEqual(tool(r, *bad, "--approve").returncode, 1)  # unauthorized closer
            no_findings = ARGS[:ARGS.index("--findings")] + ARGS[ARGS.index("--limitations"):]
            self.assertEqual(tool(r, *no_findings, "--approve").returncode, 1)  # findings required
            self.assertEqual(tool(r, "--gates", GATE, "--reopen").returncode, 1)  # not closed yet
            self.assertFalse((r / "v2/tracking/gate_closures.json").exists())
            self.assertEqual(tool(r, *ARGS, "--approve").returncode, 0)
            self.assertEqual(tool(r, *ARGS, "--approve").returncode, 1)  # already closed
            self.assertEqual(len(ledger(r)), 1)

    def test_hand_edited_bad_records_are_validation_errors(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            approved_i3(r)
            base = {"closure_id": "C001", "gate_id": GATE, "disposition": "CLOSED", "evidence_commit": SHA,
                    "closed_at": "2026-10-13T00:00:00Z", "closed_by": "Dinesh",
                    "reviewer": {"name": "D", "role": "owner"}, "scope_reviewed": {"milestone_ids": ["KOS-I3"], "task_ids": []},
                    "findings": "f", "limitations": "l", "rationale": "r"}
            cases = {"unauthorized": dict(base, closed_by="Eve"), "no commit": dict(base, evidence_commit=None),
                     "narrow scope": dict(base, scope_reviewed={"milestone_ids": [], "task_ids": []}),
                     "blank findings": dict(base, findings=" "), "unknown gate": dict(base, gate_id="GATE-X"),
                     "no reviewer role": dict(base, reviewer={"name": "D", "role": ""}),
                     "extra key": dict(base, sneaky=1)}
            for label, rec in cases.items():
                (r / "v2/tracking/gate_closures.json").write_text(json.dumps({"closures": [rec]}))
                p = consolidate(r)
                self.assertEqual(p.returncode, 1, label)
                self.assertFalse(row(r, "I3-001")["credit"], label)

    def test_peer_ledger_allocation_warning_and_refusal(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            peer = Path(d) / "peer.json"
            peer.write_text(json.dumps({"closures": [{"closure_id": "C005"}]}))
            p = tool(r, *ARGS, "--approve", "--peer-ledger", str(peer))
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(ledger(r)[0]["closure_id"], "C006")
            self.assertNotIn("WARNING", p.stderr)
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            p = tool(r, *ARGS, "--approve")
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("WARNING: cross-authority", p.stderr)
            self.assertEqual(ledger(r)[0]["closure_id"], "C001")
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            bad = Path(d) / "bad.json"
            bad.write_text("not json")
            p = tool(r, *ARGS, "--approve", "--peer-ledger", str(bad))
            self.assertEqual(p.returncode, 1)
            self.assertFalse((r / "v2/tracking/gate_closures.json").exists())

    def test_peer_ledger_with_c015_allocates_c016_and_bad_peers_are_refused(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            peer = Path(d) / "peer.json"
            peer.write_text(json.dumps({"closures": [{"closure_id": f"C{i:03d}"} for i in range(1, 16)]}))
            p = tool(r, *ARGS, "--approve", "--peer-ledger", str(peer))
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(ledger(r)[0]["closure_id"], "C016")
        for label, body in {"duplicate ids": {"closures": [{"closure_id": "C001"}, {"closure_id": "C001"}]},
                            "no closures key": {"x": []}, "closures not a list": {"closures": 5},
                            "record not an object": {"closures": ["C001"]}}.items():
            with tempfile.TemporaryDirectory() as d:
                r = make_root(d)
                bad = Path(d) / "bad.json"
                bad.write_text(json.dumps(body))
                p = tool(r, *ARGS, "--approve", "--peer-ledger", str(bad))
                self.assertEqual(p.returncode, 1, label)
                self.assertFalse((r / "v2/tracking/gate_closures.json").exists(), label)

    def test_dry_run_does_not_warn_about_peer_ledger(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            p = tool(r, *ARGS)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertNotIn("WARNING", p.stderr)

    def test_close_reopen_close_sequence_restores_credit(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            approved_i3(r)
            self.assertEqual(tool(r, *ARGS, "--approve").returncode, 0)
            reopen = ["--gates", GATE, "--closer", "Dinesh", "--reviewer-name", "Dinesh", "--reviewer-role", "owner",
                      "--findings", "x", "--limitations", "none", "--reason", "reopen", "--reopen", "--approve"]
            self.assertEqual(tool(r, *reopen).returncode, 0)
            self.assertEqual(tool(r, *ARGS, "--approve").returncode, 0)
            self.assertEqual([(c["closure_id"], c["disposition"]) for c in ledger(r)],
                             [("C001", "CLOSED"), ("C002", "REOPENED"), ("C003", "CLOSED")])
            self.assertEqual(consolidate(r).returncode, 0)
            gates = {g["gate_id"]: g["status"] for g in json.loads((r / "v2/tracking/consolidated_status.json").read_text())["gates"]}
            self.assertEqual(gates[GATE], "CLOSED")
            self.assertTrue(row(r, "I3-001")["credit"])  # credit comes from the task's own approval plus the gate state

    def test_duplicate_closure_id_in_hand_edited_ledger_is_an_error(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            approved_i3(r)
            rec = {"closure_id": "C001", "gate_id": GATE, "disposition": "CLOSED", "evidence_commit": SHA,
                   "closed_at": "2026-10-13T00:00:00Z", "closed_by": "Dinesh",
                   "reviewer": {"name": "D", "role": "owner"}, "scope_reviewed": {"milestone_ids": ["KOS-I3"], "task_ids": []},
                   "findings": "f", "limitations": "l", "rationale": "r"}
            (r / "v2/tracking/gate_closures.json").write_text(json.dumps({"closures": [rec, dict(rec)]}))
            p = consolidate(r)
            self.assertEqual(p.returncode, 1)
            self.assertIn("duplicate closure_id", p.stdout + p.stderr)


def commit_warnings(r):
    c = json.loads((r / "v2/tracking/consolidated_status.json").read_text())
    return [w for w in c["warnings"] if "not tied to the same commit" in w]


def with_commit(commit):
    a = list(ARGS)
    a[a.index(SHA)] = commit
    return a


class ClosureCommitWarning(unittest.TestCase):
    def test_mismatch_warns_without_changing_credit_or_exit_code(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            approved_i3(r)
            self.assertEqual(tool(r, *with_commit(OTHER), "--approve").returncode, 0)
            self.assertEqual(consolidate(r).returncode, 0)
            w = commit_warnings(r)
            self.assertEqual(len(w), 1, w)
            self.assertIn(f"gate {GATE}: closure C001 reviewed {OTHER[:7]}", w[0])
            self.assertIn("none of the 1 approved in-scope task(s)", w[0])
            self.assertIn(f"I3-001 on {SHA[:7]}", w[0])
            self.assertTrue(row(r, "I3-001")["credit"])

    def test_same_commit_no_approval_and_reopened_gate_do_not_warn(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            approved_i3(r)
            self.assertEqual(tool(r, *ARGS, "--approve").returncode, 0)
            consolidate(r)
            self.assertEqual(commit_warnings(r), [])
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            write_sources(r, "I3-001", GOOD)
            self.assertEqual(tool(r, *with_commit(OTHER), "--approve").returncode, 0)
            consolidate(r)
            self.assertEqual(commit_warnings(r), [])  # no approval in scope to compare
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            approved_i3(r)
            self.assertEqual(tool(r, *with_commit(OTHER), "--approve").returncode, 0)
            p = tool(r, "--gates", GATE, "--closer", "Dinesh", "--reviewer-name", "Dinesh", "--reviewer-role", "owner",
                     "--findings", "f", "--limitations", "none", "--reason", "reopen", "--reopen", "--approve")
            self.assertEqual(p.returncode, 0, p.stderr)
            consolidate(r)
            self.assertEqual(commit_warnings(r), [])

    def test_partial_mismatch_dedup_and_deterministic_example(self):
        gate = {"gate_id": "G", "status": "CLOSED", "closure_id": "C001", "evidence_commit": SHA,
                "scope": {"task_ids": ["T-1", "T-2"], "milestone_ids": ["M"]}}
        tasks = {"T-1": {"milestone_id": "M"}, "T-2": {"milestone_id": "M"}, "T-3": {"milestone_id": "M"},
                 "T-4": {"milestone_id": "X"}}

        def ap(commit, acc="PASS"):
            return {"source_commit": commit, "acceptance": acc, "review_status": "APPROVED"}
        eff = {"T-1": ap(SHA), "T-2": ap(OTHER), "T-3": ap(OTHER), "T-4": ap(OTHER)}
        w = cs.closure_commit_warnings([gate], tasks, eff)
        self.assertEqual(len(w), 1)
        self.assertIn("2 of 3 approved in-scope tasks rest on a different commit (e.g. T-2 on", w[0])  # T-4 out of scope
        self.assertEqual(w, cs.closure_commit_warnings([gate], tasks, dict(reversed(list(eff.items())))))
        eff["T-2"] = ap(OTHER, "FAIL")
        eff["T-3"] = ap(SHA)
        self.assertEqual(cs.closure_commit_warnings([gate], tasks, eff), [])  # non-PASS ignored; rest match
        self.assertEqual(cs.closure_commit_warnings([dict(gate, status="OPEN")], tasks, {"T-1": ap(OTHER)}), [])
        self.assertEqual(cs.closure_commit_warnings([dict(gate, evidence_commit=None)], tasks, {"T-1": ap(OTHER)}), [])


class ClosedGateNote(unittest.TestCase):
    def test_frozen_open_note_is_kept_but_not_presented_as_current(self):
        gates = [{"gate_id": "G", "status": "OPEN", "note": "OPEN per Community MILESTONE_STATUS.md. Scope is x."},
                 {"gate_id": "H", "status": "OPEN", "note": "OPEN per Community MILESTONE_STATUS.md."},
                 {"gate_id": "N", "status": "OPEN"}]
        closure = {"closure_id": "C007", "closed_at": "2026-11-20T16:11:35Z", "closed_by": "Dinesh",
                   "evidence_commit": SHA, "reviewer": {"name": "x", "role": "y"}, "limitations": "l"}
        eff = {g["gate_id"]: g for g in cs.effective_gates(gates, {"G": closure, "N": dict(closure, closure_id="C008")})}
        self.assertEqual(eff["G"]["frozen_note"], gates[0]["note"])
        self.assertNotIn("OPEN per", eff["G"]["note"])
        self.assertIn("CLOSED by closure C007 (2026-11-20).", eff["G"]["note"])
        self.assertEqual(eff["H"]["note"], gates[1]["note"])  # still open: note unchanged
        self.assertNotIn("frozen_note", eff["H"])
        self.assertNotIn("note", eff["N"])  # closed gate without a note gets none invented
        self.assertNotIn("frozen_note", eff["N"])
        self.assertEqual(gates[0]["note"], "OPEN per Community MILESTONE_STATUS.md. Scope is x.")  # input not mutated

    def test_generated_status_and_baseline_agree_after_closure_and_reopen(self):
        with tempfile.TemporaryDirectory() as d:
            r = make_root(d)
            approved_i3(r)
            base_before = (r / "v2/tracking/baseline.json").read_bytes()
            self.assertEqual(tool(r, *ARGS, "--approve").returncode, 0)
            consolidate(r)
            g = {x["gate_id"]: x for x in json.loads((r / "v2/tracking/consolidated_status.json").read_text())["gates"]}
            self.assertEqual(g[GATE]["status"], "CLOSED")
            self.assertNotIn("OPEN per", g[GATE].get("note", ""))
            self.assertIn("OPEN per", g[GATE]["frozen_note"])
            self.assertIn("OPEN per", g["GATE-KOS-I4-SAFETY"]["note"])  # I4 gate untouched
            self.assertEqual((r / "v2/tracking/baseline.json").read_bytes(), base_before)  # baseline never edited


if __name__ == "__main__":
    unittest.main()
