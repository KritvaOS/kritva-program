#!/usr/bin/env python3
"""Milestone labels in the generated views: M1 says what it measures, M4 has one name (the plan title)."""
import json, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import dashboard as D  # noqa: E402
import planning as P  # noqa: E402
import plan_register as R  # noqa: E402


def view_doc(m1_title):
    """Smallest consolidated document that draws the milestone table."""
    return {"generated_at": "2026-12-15T00:00:00Z",
            "plan_register": {"titles": {"M1": m1_title},
                              "by_milestone": {"M1": {"rows": 0, "point": 0, "low": 0, "high": 0, "baseline": 40, "accepted": 32}},
                              "rows": 0, "point": 0, "low": 0, "high": 0, "v2_baseline_weight": 40, "v2_accepted_weight": 32, "by_repo": {}},
            "v2_plan": {"milestones": [{"id": "V2-M1", "phase": "P1 STUDIO", "target_date": "2026-12-31", "closed": True}]},
            "by_milestone": {}, "milestone_alignment": [], "tasks": []}


class QualifiedTitle(unittest.TestCase):
    def test_qualifier_is_not_a_title_change(self):
        lines = D.milestone_table_lines(view_doc("STUDIO (what it measures)"))
        row = next(l for l in lines if l.startswith("| M1 |"))
        self.assertIn("| M1 | STUDIO (what it measures) | 2026-12-31 |", row)
        self.assertNotIn("*", row)
        self.assertFalse(any("must be re-confirmed" in l for l in lines))

    def test_a_different_name_is_still_flagged(self):
        lines = D.milestone_table_lines(view_doc("OTHER NAME (what it measures)"))
        self.assertTrue(any(l.startswith("| M1 | OTHER NAME (what it measures) | 2026-12-31 *") for l in lines))


class OneNameForM4(unittest.TestCase):
    def setUp(self):
        self.data = P.load(ROOT)
        self.m4 = next(x for x in self.data["milestones"]["milestones"] if x["id"] == "V2-M4")

    def test_milestone_plan_uses_the_plan_title(self):
        text = P.render_milestones(self.data)
        self.assertIn(f"| V2-M4 | P4 {self.m4['plan_title']} |", text)
        self.assertIn(f"### V2-M4 P4 {self.m4['plan_title']}", text)
        self.assertNotRegex(text, r"V2-M4 \|? ?P4 BOOKING")

    def test_detail_view_uses_the_plan_title(self):
        vp = {"program_start": "2026-09-14", "horizon_end": "2027-10-14", "pending_decisions": 0, "blocking_decisions": 0,
              "pending_reviews": 0, "milestones": P.summary(self.data)["milestones"]}
        text = "\n".join(D.plan_lines({"v2_plan": vp}))
        self.assertIn(f"| V2-M4 | P4 {self.m4['plan_title']} |", text)
        self.assertNotIn("| V2-M4 | P4 BOOKING & COMMERCIAL |", text)


class Committed(unittest.TestCase):
    def test_m1_title_says_what_it_measures(self):
        t = R.titles((ROOT / R.FILE).read_text(encoding="utf-8"))["M1"]
        self.assertRegex(t, r"^STUDIO \(.*contracts.*no Studio code\)$")

    def test_committed_views_give_m4_one_name(self):
        for f in ("v2/planning/V2_MILESTONE_PLAN.md", "v2/tracking/STATUS_DETAIL.md", "v2/tracking/STATUS_VIEW.md"):
            text = (ROOT / f).read_text(encoding="utf-8")
            for line in text.splitlines():
                if re.match(r"^(\| (V2-)?M4 \||### V2-M4 )", line):
                    self.assertNotIn("BOOKING & COMMERCIAL", line, f)


if __name__ == "__main__":
    unittest.main()
