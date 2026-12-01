"""Schedule health, execution state and period change (display only; never credit)."""
import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import dashboard as D  # noqa: E402
import schedule_health as S  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def m(target="2027-01-31", closed=False, hold=False, accepted=0, total=40):
    return {"closed": closed, "hold": hold, "target_date": target, "accepted": accepted, "total": total}


class Rules(unittest.TestCase):
    AS_OF = "2026-11-30"

    def test_days_left(self):
        self.assertEqual(S.days_left("2026-12-31", self.AS_OF), 31)
        self.assertEqual(S.days_left("2026-11-29", self.AS_OF), -1)
        self.assertIsNone(S.days_left(None, self.AS_OF))
        self.assertIsNone(S.days_left("not a date", self.AS_OF))
        self.assertIsNone(S.days_left("2026-12-31", ""))

    def test_amber_needs_both_few_days_and_low_completion(self):
        self.assertEqual(S.milestone_health(m("2026-12-31", accepted=19), self.AS_OF, [])[0], "AMBER")  # 31 days, 47.5%
        self.assertEqual(S.milestone_health(m("2026-12-31", accepted=31), self.AS_OF, [])[0], "GREEN")  # 77.5% complete
        self.assertEqual(S.milestone_health(m("2027-02-15", accepted=5), self.AS_OF, [])[0], "GREEN")  # 77 days, low completion

    def test_thresholds_are_strict(self):
        # exactly 45 days left is not "fewer than 45"; exactly 75% is not "below 75%"
        self.assertEqual(S.days_left("2027-01-14", self.AS_OF), 45)
        self.assertEqual(S.milestone_health(m("2027-01-14", accepted=0), self.AS_OF, [])[0], "GREEN")
        self.assertEqual(S.milestone_health(m("2027-01-13", accepted=0), self.AS_OF, [])[0], "AMBER")
        self.assertEqual(S.milestone_health(m("2027-01-13", accepted=30, total=40), self.AS_OF, [])[0], "GREEN")
        self.assertEqual(S.milestone_health(m("2027-01-13", accepted=29, total=40), self.AS_OF, [])[0], "AMBER")

    def test_target_passed_and_open_is_red_but_closed_is_green(self):
        self.assertEqual(S.milestone_health(m("2026-11-08", accepted=10), self.AS_OF, [])[0], "RED")
        self.assertEqual(S.milestone_health(m("2026-11-08", closed=True, accepted=40), self.AS_OF, [])[0], "GREEN")
        self.assertEqual(S.milestone_health(m("2026-11-30", accepted=10), self.AS_OF, [])[0], "AMBER")  # due today is not yet passed

    def test_blocking_decision_makes_amber_even_with_time_in_hand(self):
        h, why = S.milestone_health(m("2027-09-15", accepted=0), self.AS_OF, ["PD-9"])
        self.assertEqual(h, "AMBER")
        self.assertIn("PD-9", " ".join(why))

    def test_hold_has_no_date_rule(self):
        self.assertEqual(S.milestone_health(m(None, hold=True), self.AS_OF, ["PD-2"])[0], "HOLD")

    def test_missing_inputs_are_unknown_never_green(self):
        self.assertEqual(S.milestone_health(m(None), self.AS_OF, [])[0], "UNKNOWN")
        self.assertEqual(S.milestone_health(m("garbage"), self.AS_OF, [])[0], "UNKNOWN")
        self.assertEqual(S.milestone_health(m("2027-01-31"), "", [])[0], "UNKNOWN")
        self.assertEqual(S.milestone_health(m("2026-12-15", total=0), self.AS_OF, [])[0], "UNKNOWN")  # inside the window, nothing to measure

    def test_closed_milestone_ignores_a_bad_date_only_after_the_closed_check(self):
        self.assertEqual(S.milestone_health(m(None, closed=True), self.AS_OF, [])[0], "GREEN")


def plan(generated="2026-11-30T12:00:00Z", **over):
    """Smallest consolidated document the schedule block needs."""
    c = {"generated_at": generated,
         "v2_plan": {"milestones": [{"id": "V2-M0", "phase": "P0 A", "target_date": "2026-11-08", "closed": True},
                                    {"id": "V2-M1", "phase": "P1 B", "target_date": "2026-12-31", "closed": False},
                                    {"id": "V2-M2", "phase": "P2 C", "target_date": "2027-02-15", "closed": False},
                                    {"id": "V2-M6", "phase": "P6 D", "target_date": None, "closed": False}]},
         "plan_register": {"titles": {"M1": "STUDIO"}, "tasks": [],
                           "by_milestone": {"M0": {"baseline": 10, "accepted": 10, "point": 0, "rows": 0},
                                            "M1": {"baseline": 20, "accepted": 10, "point": 20, "rows": 2},
                                            "M2": {"baseline": 5, "accepted": 5, "point": 50, "rows": 4}}},
         "sequence": [{"milestone": "M1", "started": True, "status": "OK", "waiver": [], "open_predecessors": [], "depends_on": ["M0"]},
                      {"milestone": "M2", "started": True, "status": "WAIVED", "waiver": ["D-1"], "open_predecessors": ["M1"], "depends_on": ["M1"]}],
         "tasks": []}
    c.update(over)
    return c


class Compute(unittest.TestCase):
    def test_none_without_plan_data(self):
        self.assertIsNone(S.compute({"generated_at": "2026-11-30T00:00:00Z"}))
        self.assertIsNone(S.compute(plan(v2_plan=None)))
        self.assertIsNone(S.compute(plan(plan_register=None)))

    def test_rows_dimensions_and_overall(self):
        sc = S.compute(plan())
        rows = {r["milestone"]: r for r in sc["milestones"]}
        self.assertEqual((rows["M0"]["execution"], rows["M0"]["health"]), ("CLOSED", "GREEN"))
        self.assertEqual((rows["M1"]["execution"], rows["M1"]["health"], rows["M1"]["days_left"]), ("IN_PROGRESS", "AMBER", 31))
        self.assertEqual((rows["M2"]["execution"], rows["M2"]["health"], rows["M2"]["sequence"]), ("IN_PROGRESS", "GREEN", "WAIVED"))
        self.assertEqual((rows["M6"]["execution"], rows["M6"]["health"], rows["M6"]["days_left"]), ("HOLD", "HOLD", None))
        self.assertEqual(sc["overall"]["health"], "AMBER")
        self.assertIn("M1", sc["overall"]["reason"])
        self.assertEqual(sc["next"], "M1")

    def test_a_waiver_alone_never_makes_a_milestone_amber(self):
        rows = {r["milestone"]: r for r in S.compute(plan())["milestones"]}
        self.assertEqual(rows["M2"]["sequence"], "WAIVED")
        self.assertEqual(rows["M2"]["health"], "GREEN")

    def test_not_started_far_milestone_is_green(self):
        c = plan()
        c["plan_register"]["by_milestone"]["M2"] = {"baseline": 0, "accepted": 0, "point": 50, "rows": 4}
        c["sequence"][1]["started"] = False
        rows = {r["milestone"]: r for r in S.compute(c)["milestones"]}
        self.assertEqual((rows["M2"]["execution"], rows["M2"]["health"]), ("NOT_STARTED", "GREEN"))

    def test_unknown_outranks_green_overall(self):
        c = plan()
        c["v2_plan"]["milestones"][2]["target_date"] = "bad"
        sc = S.compute(c)
        rows = {r["milestone"]: r for r in sc["milestones"]}
        self.assertEqual(rows["M2"]["health"], "UNKNOWN")
        c["plan_register"]["by_milestone"]["M1"]["accepted"] = 40  # M1 no longer AMBER (100% complete)
        self.assertEqual(S.compute(c)["overall"]["health"], "UNKNOWN")

    def test_overall_is_never_green_when_nothing_is_open(self):
        c = plan()
        for x in c["v2_plan"]["milestones"]:
            x["closed"] = True
        self.assertEqual(S.compute(c)["overall"]["health"], "UNKNOWN")

    def test_blocking_decision_from_the_plan_data_marks_its_milestone(self):
        class FakePl:
            @staticmethod
            def pending_decisions(_):
                return [{"record_id": "PD-7", "blocking": True, "blocks": ["V2-M2"]}, {"record_id": "PD-8", "blocking": False, "blocks": ["V2-M2"]}]
        sys.modules["planning"], saved = FakePl, sys.modules.get("planning")
        try:
            rows = {r["milestone"]: r for r in S.compute(plan(v2_plan_data={"x": 1}))["milestones"]}
        finally:
            if saved is not None:
                sys.modules["planning"] = saved
            else:
                del sys.modules["planning"]
        self.assertEqual(rows["M2"]["health"], "AMBER")
        self.assertEqual(rows["M2"]["blocking_decisions"], ["PD-7"])


class Period(unittest.TestCase):
    F1 = {"accepted": 244, "total": 497, "tasks_accepted": 60, "tasks_total": 112}
    F2 = {"accepted": 249, "total": 516, "tasks_accepted": 61, "tasks_total": 115}

    def test_first_record_has_no_since(self):
        p = S.period_record(None, self.F2, "2026-11-30T12:00:00Z")
        self.assertIsNone(p["since"])
        self.assertIsNone(S.period_text(p))
        self.assertIsNone(S.period_record(None, None, "2026-11-30T12:00:00Z"))

    def test_previous_without_figures_is_a_first_record(self):
        p = S.period_record({"generated_at": "2026-11-28T00:00:00Z"}, self.F2, "2026-11-30T12:00:00Z")
        self.assertIsNone(p["since"])

    def test_changed_figures_record_from_and_to(self):
        prev = {"generated_at": "2026-11-28T08:00:00Z", "consolidated_facts": self.F1}
        p = S.period_record(prev, self.F2, "2026-11-30T12:00:00Z")
        self.assertEqual((p["since"], p["from"], p["to"]), ("2026-11-28T08:00:00Z", self.F1, self.F2))
        t = S.period_text(p)
        self.assertIn("Accepted weight +5 (244 to 249)", t)
        self.assertIn("total scope +19 (497 to 516)", t)
        self.assertIn("share -0.8 points (49.1% to 48.3%)", t)
        self.assertIn("tasks accepted +1", t)
        self.assertIn("scope grew faster than accepted weight", t)  # a falling share is explained, not read as lost work

    def test_unchanged_figures_carry_the_record_over(self):
        old = {"since": "2026-11-28T08:00:00Z", "recorded_at": "2026-11-30T12:00:00Z", "from": self.F1, "to": self.F2}
        prev = {"generated_at": "2026-11-30T12:00:00Z", "consolidated_facts": self.F2, "period": old}
        self.assertEqual(S.period_record(prev, self.F2, "2026-12-01T09:00:00Z"), old)

    def test_no_explanation_when_share_rises(self):
        a = {"accepted": 10, "total": 100, "tasks_accepted": 1, "tasks_total": 10}
        b = {"accepted": 20, "total": 100, "tasks_accepted": 2, "tasks_total": 10}
        t = S.period_text({"since": "x", "from": a, "to": b})
        self.assertIn("share +10.0 points", t)
        self.assertNotIn("grew faster", t)


class View(unittest.TestCase):
    def doc(self):
        c = plan()
        c.update({"baseline_version": 1, "baseline_approved": True, "errors": [], "warnings": [],
                  "progress": {"accepted_progress_pct": 50.0, "basis": "10/20 weight (x)"},
                  "by_milestone": {}, "gates": [], "workstreams": [], "by_workstream": {}})
        c["plan_register"].update({"rows": 6, "point": 70, "low": 60, "high": 80, "v2_baseline_weight": 25, "v2_accepted_weight": 15,
                                   "by_repo": {"Core": {"rows": 6, "point": 70, "low": 60, "high": 80, "baseline": 25, "accepted": 15, "baseline_tasks": 2, "accepted_tasks": 1}},
                                   "matrix": {}})
        c["schedule"] = S.compute(c)
        c["consolidated_facts"] = S.consolidated_facts(D.totals(c))
        return c

    def test_scorecard_and_highlights_use_computed_values(self):
        c = self.doc()
        v = "\n".join([*D.scorecard_lines(c), *D.highlights_lines(c)])
        self.assertIn("## Executive scorecard", v)
        self.assertIn("| **AMBER** |", v)
        self.assertIn("Target 2026-12-31, 31 day(s) left", v)
        self.assertIn("## Period highlights", v)
        self.assertIn("no earlier consolidated figures are recorded", v)  # first snapshot says so instead of inventing a delta
        c["period"] = S.period_record({"generated_at": "2026-11-28T00:00:00Z", "consolidated_facts": {"accepted": 5, "total": 100, "tasks_accepted": 1, "tasks_total": 9}},
                                      c["consolidated_facts"], c["generated_at"])
        self.assertIn("Accepted weight +", "\n".join(D.highlights_lines(c)))

    def test_nothing_is_drawn_without_the_schedule_block(self):
        c = self.doc()
        c["schedule"] = None
        self.assertEqual(D.scorecard_lines(c), [])
        self.assertEqual(D.highlights_lines(c), [])
        self.assertIn("n/a", "\n".join(D.milestone_table_lines(c)))

    def test_health_is_labelled_schedule_health_not_overall_health(self):
        c = self.doc()
        v = "\n".join([*D.scorecard_lines(c), *D.milestone_table_lines(c)]).lower()
        self.assertIn("schedule health", v)
        self.assertNotIn("overall health", v)  # the dashboard rule: no blended health figure

    def test_milestone_table_states_what_is_not_evaluated(self):
        t = "\n".join(D.milestone_table_lines(self.doc()))
        self.assertIn("Critical gate failure and dependency risk are not yet defined", t)
        self.assertIn("a sequence flag, not a schedule risk", t)
        self.assertRegex(t, r"\| M1 \| STUDIO \| 2026-12-31 \* \| 31 \| IN_PROGRESS \| OK \| AMBER \|")
        self.assertRegex(t, r"\| M2 \| C \| 2027-02-15 \| 77 \| IN_PROGRESS \| WAIVED \| GREEN \|")

    def test_attention_table_has_severity_and_never_invents_owner_or_due(self):
        rows = D.owner_action_rows(self.doc())
        m1 = [r for r in rows if r[0].startswith("M1 schedule health")]
        self.assertEqual(len(m1), 1)
        self.assertEqual((m1[0][2], m1[0][4]), ("UNASSIGNED; due NO_DUE_DATE_RECORDED", "MEDIUM"))
        t = "\n".join(D.attention_lines(self.doc()))
        self.assertIn("| # | Severity | Item |", t)


class Committed(unittest.TestCase):
    """The committed generated files carry the new sections and stay consistent with each other."""

    def setUp(self):
        self.v = (ROOT / "v2/tracking/STATUS_VIEW.md").read_text(encoding="utf-8")
        self.d = (ROOT / "v2/tracking/STATUS_DETAIL.md").read_text(encoding="utf-8")
        self.c = json.loads((ROOT / "v2/tracking/consolidated_status.json").read_text(encoding="utf-8"))

    def test_view_has_scorecard_highlights_and_schedule_columns(self):
        for h in ("## Executive scorecard", "## Period highlights", "| Days left | Execution | Sequence | Schedule health |"):
            self.assertIn(h, self.v)
        self.assertLess(self.v.index("## Executive scorecard"), self.v.index("## Program progress at a glance"))

    def test_view_and_json_agree_on_the_headline(self):
        t = D.totals(self.c)
        self.assertIn(f"{t['acc']} / {t['tot']} weight", self.v)
        self.assertEqual(self.c["consolidated_facts"], S.consolidated_facts(t))
        self.assertEqual(self.c["schedule"]["overall"]["health"] in S.RANK, True)

    def test_no_stale_copied_figure_in_the_phase_status_source(self):
        status = (ROOT / "v2/tracking/STATUS.md").read_text(encoding="utf-8")
        self.assertNotRegex(status, r"\(\d+/\d+\)")  # figures live in STATUS_VIEW.md and cannot drift
        self.assertNotIn("244/497", self.d)

    def test_schedule_block_is_display_only(self):
        before = copy.deepcopy(self.c["progress"])
        S.compute(self.c)  # computing it again changes nothing in the document
        self.assertEqual(before, self.c["progress"])


if __name__ == "__main__":
    unittest.main()
