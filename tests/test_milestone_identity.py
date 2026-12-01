#!/usr/bin/env python3
"""Tests for the milestone identity convention: a local ID is unique only inside its program; canonical identity is '<program>::<id>'."""
import copy, json, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import planning as P  # noqa: E402
import dashboard as D  # noqa: E402


def m4():
    return {"id": "V2-M4", "program": "kritva-program", "canonical_id": "kritva-program::V2-M4",
            "plan_title": "DEVELOPER EXPERIENCE & ECOSYSTEM", "plan_date_confirmation": "Dinesh, chat, 2026-12-01",
            "intentionally_differs_from": {"canonical_id": "kritva-enterprise-program::V2-M4", "title": "BOOKING & COMMERCIAL", "decision": "D-185"}}


class Rules(unittest.TestCase):
    def test_valid_record_has_no_problems(self):
        self.assertEqual(P.identity_problems([m4()]), [])

    def test_milestones_without_identity_fields_are_ignored(self):
        self.assertEqual(P.identity_problems([{"id": "V2-M1"}]), [])

    def test_canonical_id_must_match_program_and_id(self):
        x = m4(); x["canonical_id"] = "kritva-enterprise-program::V2-M4"
        self.assertTrue(any("canonical_id" in e for e in P.identity_problems([x])))

    def test_duplicate_canonical_id(self):
        self.assertTrue(any("duplicate" in e for e in P.identity_problems([m4(), m4()])))

    def test_plan_title_needs_date_confirmation(self):
        x = m4(); del x["plan_date_confirmation"]
        self.assertTrue(any("plan_date_confirmation" in e for e in P.identity_problems([x])))

    def test_difference_must_name_another_program_and_a_decision(self):
        x = m4(); x["intentionally_differs_from"]["canonical_id"] = "kritva-program::V2-M4"
        self.assertTrue(any("another program" in e for e in P.identity_problems([x])))
        x = m4(); x["intentionally_differs_from"]["decision"] = "TBD"
        self.assertTrue(any("decision record" in e for e in P.identity_problems([x])))
        for ok in ("ED-104", "PUB:D-186", "ENT:ED-104", "D-186"):
            x = m4(); x["intentionally_differs_from"]["decision"] = ok
            self.assertEqual(P.identity_problems([x]), [], ok)
        x = m4(); del x["intentionally_differs_from"]["title"]
        self.assertTrue(any("needs canonical_id, title and decision" in e for e in P.identity_problems([x])))

    def test_difference_needs_a_different_title(self):
        x = m4(); x["plan_title"] = "BOOKING & COMMERCIAL"
        self.assertTrue(any("differs from" in e for e in P.identity_problems([x])))

    def test_other_program_milestone_id_must_match_local_id(self):
        x = m4(); x["intentionally_differs_from"]["canonical_id"] = "kritva-enterprise-program::V2-M7"
        self.assertTrue(any("<other-program>::V2-M4" in e for e in P.identity_problems([x])))


class Committed(unittest.TestCase):
    """Pins the recorded M4 identity: changing it needs a decision, not a silent edit."""
    def setUp(self):
        self.ms = {x["id"]: x for x in json.loads((ROOT / "v2/planning/milestones.json").read_text())["milestones"]}

    def test_m4_identity_is_pinned(self):
        x = self.ms["V2-M4"]
        self.assertEqual(x["canonical_id"], "kritva-program::V2-M4")
        self.assertEqual(x["plan_title"], "DEVELOPER EXPERIENCE & ECOSYSTEM")
        self.assertEqual(x["intentionally_differs_from"]["canonical_id"], "kritva-enterprise-program::V2-M4")
        self.assertEqual(x["intentionally_differs_from"]["title"], "BOOKING & COMMERCIAL")
        self.assertEqual(x["target_date"], "2027-05-31")

    def test_recorded_decision_exists_in_the_decision_log(self):
        d = self.ms["V2-M4"]["intentionally_differs_from"]["decision"]
        self.assertTrue(re.search(rf"^\| {d} \|", (ROOT / "v2/DECISIONS.md").read_text(), re.M))

    def test_committed_plan_validates(self):
        self.assertEqual(P.identity_problems(list(self.ms.values())), [])

    def test_frozen_phase_name_is_unchanged(self):
        self.assertEqual(self.ms["V2-M4"]["phase_name"], "BOOKING & COMMERCIAL")


class View(unittest.TestCase):
    def test_view_shows_scope_note_not_asterisk_footnote(self):
        text = (ROOT / "v2/tracking/STATUS_VIEW.md").read_text()
        self.assertIn("Scope note (kritva-program::V2-M4)", text)
        self.assertNotIn("must be re-confirmed", text)
        self.assertNotRegex(text, r"\| M4 \|[^\n]*\*")


if __name__ == "__main__":
    unittest.main()
