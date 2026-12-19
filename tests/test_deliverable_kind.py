#!/usr/bin/env python3
"""Deliverable kind per baseline task (Owner decision Q-OD-03, option 2a, 2026-12-19).

Every baseline task has exactly one of the five kinds; ambiguous ones carry a question for the Owner; and the kind is
kept apart from execution, acceptance, credit and readiness (the consolidated measures do not change with it).
"""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import deliverable_kind as dk  # noqa: E402

DOC = json.loads((ROOT / dk.FILE).read_text(encoding="utf-8"))
BASE = json.loads((ROOT / "v2/tracking/baseline.json").read_text(encoding="utf-8"))
IDS = [t["id"] for t in BASE["tasks"]]
DATA = json.loads((ROOT / "v2/tracking/consolidated_status.json").read_text(encoding="utf-8"))


class CommittedFile(unittest.TestCase):
    def test_every_baseline_task_has_exactly_one_valid_kind(self):
        self.assertEqual(dk.validate(DOC, IDS), [])
        self.assertEqual(set(DOC["tasks"]), set(IDS))
        self.assertEqual(len(DOC["tasks"]), 70)

    def test_the_five_kinds_in_order(self):
        self.assertEqual(tuple(DOC["kinds"]), ("record", "specification", "software", "integration", "hardware"))

    def test_matches_the_baseline_version(self):
        self.assertEqual(DOC["baseline_version"], BASE["baseline_version"])

    def test_skill_001_is_specification_under_d225(self):
        self.assertEqual(DOC["tasks"]["KOS-SKILL-001"]["kind"], "specification")
        self.assertFalse(DOC["tasks"]["KOS-SKILL-001"]["owner_review"])

    def test_no_task_requiring_physical_work_is_below_hardware_without_review(self):
        for t in BASE["tasks"]:
            if t.get("requires_physical"):
                e = DOC["tasks"][t["id"]]
                self.assertTrue(e["kind"] == "hardware" or e["owner_review"], t["id"])

    def test_ambiguous_entries_carry_a_question(self):
        for tid, e in DOC["tasks"].items():
            if e["owner_review"]:
                self.assertTrue(e.get("question"), tid)


class Validation(unittest.TestCase):
    def test_a_missing_task_is_an_error(self):
        d = copy.deepcopy(DOC)
        del d["tasks"]["KOS-SKILL-001"]
        self.assertIn("KOS-SKILL-001: baseline task has no deliverable kind", dk.validate(d, IDS))

    def test_an_unknown_task_is_an_error(self):
        d = copy.deepcopy(DOC)
        d["tasks"]["KOS-NOPE-001"] = {"kind": "record", "basis": "x", "owner_review": False}
        self.assertIn("KOS-NOPE-001: not a baseline task", dk.validate(d, IDS))

    def test_an_unknown_kind_is_an_error(self):
        d = copy.deepcopy(DOC)
        d["tasks"]["KOS-SKILL-001"]["kind"] = "prototype"
        self.assertTrue(any("KOS-SKILL-001: kind 'prototype'" in e for e in dk.validate(d, IDS)))

    def test_two_kinds_are_not_allowed(self):
        d = copy.deepcopy(DOC)
        d["tasks"]["KOS-SKILL-001"]["kind"] = ["specification", "software"]
        self.assertTrue(any(e.startswith("KOS-SKILL-001: kind") for e in dk.validate(d, IDS)))

    def test_review_without_question_is_an_error(self):
        d = copy.deepcopy(DOC)
        d["tasks"]["KOS-SKILL-001"]["owner_review"] = True
        self.assertIn("KOS-SKILL-001: owner_review is true but no question is given", dk.validate(d, IDS))

    def test_extra_keys_are_rejected(self):
        d = copy.deepcopy(DOC)
        d["tasks"]["KOS-SKILL-001"]["credit"] = True
        self.assertTrue(any("unknown keys ['credit']" in e for e in dk.validate(d, IDS)))

    def test_kinds_out_of_order_are_rejected(self):
        d = copy.deepcopy(DOC)
        d["kinds"] = list(reversed(d["kinds"]))
        self.assertTrue(any(e.startswith("kinds must be exactly") for e in dk.validate(d, IDS)))


class KeptApart(unittest.TestCase):
    def test_consolidated_status_carries_the_summary(self):
        s = DATA["deliverable_kind"]
        self.assertEqual(sum(s["counts"].values()), 70)
        self.assertEqual(s["by_task"], {t: e["kind"] for t, e in DOC["tasks"].items()})

    def test_kind_is_not_mixed_into_task_rows_or_measures(self):
        for t in DATA["tasks"]:
            self.assertNotIn("deliverable_kind", t)
        self.assertNotIn("deliverable_kind", json.dumps(DATA["measures"]))

    def test_status_detail_lists_the_owner_review_tasks(self):
        text = (ROOT / "v2/tracking/STATUS_DETAIL.md").read_text(encoding="utf-8")
        self.assertIn("## Deliverable kind (Q-OD-03, option 2a)", text)
        self.assertIn(f"Waiting for the Owner's review ({len(DATA['deliverable_kind']['owner_review'])})", text)


if __name__ == "__main__":
    unittest.main()
