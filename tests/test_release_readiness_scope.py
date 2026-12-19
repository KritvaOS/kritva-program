#!/usr/bin/env python3
"""Release readiness is program-level and dated (Owner decision Q-OD-03, option 1a, 2026-12-19).

The definition is unchanged: READY only when no program gate with a RELEASE blocking effect is OPEN and every
baseline task is credited. Every place that shows it says it is program-level and when it was evaluated, and never
presents it as a repository's or a deliverable's readiness.
"""
import copy
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import consolidate_status as cs  # noqa: E402
import publish_repo_progress as pub  # noqa: E402

_spec = importlib.util.spec_from_file_location("progress_report", ROOT / "tools/repo-templates/progress_report.py")
pr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pr)

DATA = json.loads((ROOT / "v2/tracking/consolidated_status.json").read_text(encoding="utf-8"))


def task(credit=True):
    return {"execution": "COMPLETE", "evidence_verified": credit, "run_verified": credit, "credit": credit}


def gate(status, effect):
    return {"gate_id": "G-1", "status": status, "blocking_effect": effect}


class Definition(unittest.TestCase):
    def test_ready_needs_no_open_release_gate_and_every_task_credited(self):
        self.assertEqual(cs.measures([task(), task()], [gate("CLOSED", ["RELEASE"])])["release_readiness"]["state"], "READY")

    def test_an_open_release_gate_is_not_ready(self):
        rr = cs.measures([task()], [gate("OPEN", ["RELEASE"])])["release_readiness"]
        self.assertEqual(rr["state"], "NOT_READY")
        self.assertEqual(rr["open_release_gates"], ["G-1"])

    def test_an_uncredited_task_is_not_ready(self):
        rr = cs.measures([task(), task(credit=False)], [])["release_readiness"]
        self.assertEqual((rr["state"], rr["uncredited_tasks"]), ("NOT_READY", 1))

    def test_an_open_gate_without_release_effect_does_not_block(self):
        self.assertEqual(cs.measures([task()], [gate("OPEN", ["CREDIT"])])["release_readiness"]["state"], "READY")

    def test_scope_and_definition_are_recorded(self):
        rr = cs.measures([task()], [])["release_readiness"]
        self.assertEqual(rr["scope"], "program")
        self.assertIn("Program-level only", rr["definition"])


class Committed(unittest.TestCase):
    def test_consolidated_status_dates_the_evaluation(self):
        rr = DATA["measures"]["release_readiness"]
        self.assertEqual(rr["scope"], "program")
        self.assertEqual(rr["evaluated_at"], DATA["generated_at"])

    def test_status_detail_says_program_level_and_date(self):
        text = (ROOT / "v2/tracking/STATUS_DETAIL.md").read_text(encoding="utf-8")
        line = next(l for l in text.splitlines() if "release readiness" in l.lower())
        self.assertIn("Program-level release readiness, evaluated " + DATA["generated_at"], line)
        self.assertIn("Not a repository's or a deliverable's readiness", line)


class RepositorySnapshot(unittest.TestCase):
    def test_snapshot_carries_scope_and_evaluation_date(self):
        for snap in pub.build_all(DATA).values():
            self.assertEqual(snap["program"]["release_scope"], "program")
            self.assertEqual(snap["program"]["release_evaluated_at"], DATA["generated_at"])

    def test_report_row_is_program_level_and_dated(self):
        snap = next(iter(pub.build_all(DATA).values()))
        row = next(l for l in pr.render(snap).splitlines() if l.startswith("| Release readiness |"))
        self.assertIn("Program-level only: " + snap["program"]["release_state"], row)
        self.assertIn("evaluated " + DATA["generated_at"], row)
        self.assertIn("not this repository's or any deliverable's readiness", row)
        # The condition is labelled as READY's definition, so a NOT_READY row can't read as if it were met.
        self.assertIn("(READY means no open program release gate and every baseline task credited)", row)

    def test_older_snapshot_without_the_new_fields_falls_back_to_generated_at(self):
        snap = copy.deepcopy(next(iter(pub.build_all(DATA).values())))
        del snap["program"]["release_evaluated_at"]
        row = next(l for l in pr.render(snap).splitlines() if l.startswith("| Release readiness |"))
        self.assertIn("evaluated " + snap["program"]["generated_at"], row)


if __name__ == "__main__":
    unittest.main()
