"""Tests for tools/demo_register.py (display only; KRP-ENG-002). Fixtures are built here: no live counts or weights."""
import copy
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import demo_register as D  # noqa: E402

BASE = {"T-1", "T-2", "T-3"}
PLAN = {"P-9"}


def demo(**kw):
    d = {"id": "SW-DEMO-01", "title": "Sample", "kind": "software", "readiness": "NOT_ASSESSED",
         "execution": "NOT_STARTED", "mapping": None}
    d.update(kw)
    return d


def mapped(tasks=("T-1", "T-2"), **kw):
    """A software demo with a correct mapping hash; returns (demo, decision_texts)."""
    d = demo()
    m = {"mapping_version": 1, "target_milestone": "V2-M1", "required_tasks": list(tasks),
         "upstream_milestones": ["V2-M0"], "approved_by_decision": "D-900", "mapping_hash": ""}
    d["mapping"] = m
    d.update(kw)
    m["mapping_hash"] = D.mapping_hash(d["id"], d["kind"], m)
    return d, {"D-900": f"| D-900 | approves mapping {m['mapping_hash']} |"}


def reg(*demos):
    return {"schema_version": 1, "demos": list(demos)}


def problems(data, texts=None, plan=PLAN):
    return D.validate(data, BASE, plan, texts)


class Structure(unittest.TestCase):
    def test_empty_register_is_valid(self):
        self.assertEqual(problems(reg()), [])

    def test_not_mapped_demo_is_valid(self):
        self.assertEqual(problems(reg(demo(), demo(id="HW-DEMO-01", kind="hardware", readiness="HOLD"))), [])

    def test_bad_top_level(self):
        self.assertTrue(problems([]))
        self.assertTrue(any("schema_version" in e for e in problems({"schema_version": 2, "demos": []})))
        self.assertTrue(any("unknown top-level" in e for e in problems({"schema_version": 1, "demos": [], "x": 1})))
        self.assertTrue(any("demos must be a list" in e for e in problems({"schema_version": 1, "demos": {}})))

    def test_enums_id_kind_duplicates(self):
        self.assertTrue(any("readiness" in e for e in problems(reg(demo(readiness="DONE")))))
        self.assertTrue(any("execution" in e for e in problems(reg(demo(execution="DONE")))))
        self.assertTrue(any("id must look" in e for e in problems(reg(demo(id="DEMO-1")))))
        self.assertTrue(any("does not match kind" in e for e in problems(reg(demo(kind="hardware")))))
        self.assertTrue(any("duplicate" in e for e in problems(reg(demo(), demo()))))
        self.assertTrue(any("title" in e for e in problems(reg(demo(title=" ")))))
        self.assertTrue(any("unknown key" in e for e in problems(reg(demo(extra=1)))))

    def test_mapping_key_is_required(self):
        d = demo(); del d["mapping"]
        self.assertTrue(any("mapping is required" in e for e in problems(reg(d))))

    def test_all_problems_reported_together(self):
        self.assertGreaterEqual(len(problems(reg(demo(readiness="X", execution="Y", title="")))), 3)


class Readiness(unittest.TestCase):
    def test_not_mapped_cannot_be_ready_or_conditional(self):
        for r in ("READY", "CONDITIONAL"):
            self.assertTrue(any("needs an approved mapping" in e for e in problems(reg(demo(readiness=r)))), r)
        for r in ("NOT_ASSESSED", "NOT_READY", "HOLD"):
            self.assertEqual(problems(reg(demo(readiness=r))), [], r)

    def test_ready_blocked_by_unbaselined_required_task(self):
        d, t = mapped(("T-1", "P-9"), readiness="READY")
        self.assertTrue(any("not baselined" in e and "P-9" in e for e in problems(reg(d), t)))
        d, t = mapped(("T-1", "P-9"), readiness="NOT_READY")
        self.assertEqual(problems(reg(d), t), [])

    def test_ready_with_baselined_tasks_is_valid(self):
        d, t = mapped(readiness="READY")
        self.assertEqual(problems(reg(d), t), [])


class Mapping(unittest.TestCase):
    def test_valid_mapping(self):
        d, t = mapped()
        self.assertEqual(problems(reg(d), t), [])

    def test_unknown_task_id(self):
        d, t = mapped(("T-1", "ZZ-1"))
        self.assertTrue(any("ZZ-1" in e and "neither in the baseline" in e for e in problems(reg(d), t)))

    def test_mapping_shape_errors(self):
        d, t = mapped(); d["mapping"]["required_tasks"] = []
        self.assertTrue(any("at least one" in e for e in problems(reg(d), t)))
        d, t = mapped(); d["mapping"]["required_tasks"] = ["T-1", "T-1"]
        self.assertTrue(any("duplicates" in e for e in problems(reg(d), t)))
        d, t = mapped(); d["mapping"]["mapping_version"] = 0
        self.assertTrue(any("mapping_version" in e for e in problems(reg(d), t)))
        d, t = mapped(); del d["mapping"]["mapping_hash"]
        self.assertTrue(any("missing 'mapping_hash'" in e for e in problems(reg(d), t)))
        d, t = mapped(); d["mapping"]["extra"] = 1
        self.assertTrue(any("unknown key" in e for e in problems(reg(d), t)))
        d, t = mapped(); d["mapping"] = "x"
        self.assertTrue(any("object or null" in e for e in problems(reg(d), t)))

    def test_changed_mapping_needs_new_hash(self):
        d, t = mapped()
        d["mapping"]["required_tasks"].append("T-3")
        self.assertTrue(any("does not match the mapping" in e for e in problems(reg(d), t)))

    def test_hash_ignores_task_order_but_not_content(self):
        a, _ = mapped(("T-1", "T-2"))
        b, _ = mapped(("T-2", "T-1"))
        self.assertEqual(a["mapping"]["mapping_hash"], b["mapping"]["mapping_hash"])
        c, _ = mapped(("T-1", "T-3"))
        self.assertNotEqual(a["mapping"]["mapping_hash"], c["mapping"]["mapping_hash"])
        v2, _ = mapped(); v2["mapping"]["mapping_version"] = 2
        self.assertNotEqual(D.mapping_hash("SW-DEMO-01", "software", v2["mapping"]), a["mapping"]["mapping_hash"])

    def test_hash_is_bound_to_demo_id_and_kind(self):
        d, _ = mapped()
        self.assertNotEqual(D.mapping_hash("SW-DEMO-02", "software", d["mapping"]), d["mapping"]["mapping_hash"])
        self.assertNotEqual(D.mapping_hash("SW-DEMO-01", "hardware", d["mapping"]), d["mapping"]["mapping_hash"])

    def test_hash_is_stable(self):
        m = {"mapping_version": 1, "target_milestone": "V2-M1", "required_tasks": ["T-2", "T-1"], "upstream_milestones": ["V2-M0"]}
        self.assertEqual(D.mapping_hash("SW-DEMO-01", "software", m),
                         D.mapping_hash("SW-DEMO-01", "software", copy.deepcopy(m)))
        self.assertRegex(D.mapping_hash("SW-DEMO-01", "software", m), r"^[0-9a-f]{64}$")

    def test_readiness_title_note_do_not_change_hash(self):
        d, t = mapped()
        d.update(readiness="NOT_READY", execution="IN_PROGRESS", title="Renamed", note="n")
        self.assertEqual(problems(reg(d), t), [])

    def test_hash_format(self):
        d, t = mapped(); d["mapping"]["mapping_hash"] = "ABC"
        self.assertTrue(any("64 lowercase hex" in e for e in problems(reg(d), t)))


class Decisions(unittest.TestCase):
    def test_decision_must_exist_and_quote_hash(self):
        d, t = mapped()
        self.assertTrue(any("not in" in e for e in problems(reg(d), {})))
        self.assertTrue(any("does not quote" in e for e in problems(reg(d), {"D-900": "| D-900 | no hash here |"})))
        self.assertEqual(problems(reg(d), t), [])

    def test_decision_id_format(self):
        d, t = mapped(); d["mapping"]["approved_by_decision"] = "178"
        self.assertTrue(any("approved_by_decision" in e for e in problems(reg(d), t)))

    def test_decision_rows_parser(self):
        with tempfile.TemporaryDirectory() as td:
            r = Path(td); (r / "v2").mkdir()
            (r / "v2/DECISIONS.md").write_text("| ID | x |\n| D-1 | one |\n| D-22 | two abc |\ntext\n", encoding="utf-8")
            rows = D.decision_rows(r)
        self.assertEqual(set(rows), {"D-1", "D-22"})
        self.assertIn("abc", rows["D-22"])


class Cli(unittest.TestCase):
    def scratch(self, td, register):
        r = Path(td)
        (r / "v2/tracking").mkdir(parents=True)
        (r / "v2/tracking/baseline.json").write_text(json.dumps({"tasks": [{"id": i} for i in sorted(BASE)]}), encoding="utf-8")
        (r / "v2/DECISIONS.md").write_text("| D-1 | x |\n", encoding="utf-8")
        if register is not None:
            (r / "v2/tracking/demo_register.json").write_text(register, encoding="utf-8")
        return r

    def run_cli(self, r):
        return subprocess.run([sys.executable, str(ROOT / "tools/demo_register.py"), "--check", "--root", str(r)],
                              capture_output=True, text=True)

    def test_ok_and_failures(self):
        with tempfile.TemporaryDirectory() as td:
            p = self.run_cli(self.scratch(td, json.dumps(reg(demo()))))
            self.assertEqual((p.returncode, "demo_register: OK" in p.stdout), (0, True), p.stdout)
        with tempfile.TemporaryDirectory() as td:
            p = self.run_cli(self.scratch(td, json.dumps(reg(demo(readiness="READY")))))
            self.assertEqual(p.returncode, 1)
            self.assertIn("PROBLEM:", p.stdout)
        with tempfile.TemporaryDirectory() as td:
            p = self.run_cli(self.scratch(td, "{not json"))
            self.assertEqual(p.returncode, 1)
            self.assertIn("not valid JSON", p.stdout)
        with tempfile.TemporaryDirectory() as td:
            p = self.run_cli(self.scratch(td, None))
            self.assertEqual(p.returncode, 1)
            self.assertIn("is missing", p.stdout)

    def test_no_flag_prints_help(self):
        p = subprocess.run([sys.executable, str(ROOT / "tools/demo_register.py")], capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)


class Committed(unittest.TestCase):
    def test_committed_register_is_valid_against_the_real_baseline_and_decisions(self):
        self.assertEqual(D.check(ROOT), [])

    def test_module_is_display_only(self):
        src = (ROOT / "tools/demo_register.py").read_text(encoding="utf-8")
        for name in ("approvals.json", "freeze_baseline", "carry_forward"):
            self.assertNotIn(name, src)


# ---- reporting (KRP-ENG-002 PR 4) ---------------------------------------------------------------------

WAIVER = {("V2-M1", "V2-M0"): {"decision": "D-1"}}


def status(credit=(True, False, False)):
    return {"tasks": [{"task_id": f"T-{i + 1}", "weight": w, "credit": cr} for i, (w, cr) in enumerate(zip((3, 5, 2), credit))],
            "v2_plan": {"milestones": [{"id": "V2-M0", "closed": True}, {"id": "V2-M1", "closed": False}]}}


def impact(**states):
    return {"rule": "commit-gap", "tasks": {k: {"state": v} for k, v in states.items()}}


def summ(d, texts, c=None, waivers=None, imp=None, approved=("T-1", "T-2", "T-3"), plan=None):
    plan = {"P-9": {"weight": 4}} if plan is None else plan
    return D.summarize(reg(d), c or status(), BASE, plan, texts, waivers if waivers is not None else {}, imp or {}, set(approved))


def one(d, texts, **kw):
    out = summ(d, texts, **kw)
    return out["demos"][0], out["problems"]


class Summary(unittest.TestCase):
    def test_not_mapped_is_not_zero(self):
        r, p = one(demo(), None)
        self.assertEqual((r["mapping_state"], r["progress"], p), ("NOT_MAPPED", None, []))
        self.assertIn("NOT_MAPPED", D._progress_cell(r))
        self.assertNotIn("0%", D._progress_cell(r))

    def test_progress_is_accepted_weight_over_mapped_weight(self):
        d, t = mapped(("T-1", "T-2"))
        r, p = one(d, t)
        self.assertEqual(p, [])
        self.assertEqual((r["progress"]["pct"], r["progress"]["accepted_weight"], r["progress"]["mapped_weight"]), (37.5, 3, 8))
        self.assertEqual(D._progress_cell(r), "37.5% (3/8 weight)")

    def test_zero_percent_means_mapped_and_nothing_accepted(self):
        d, t = mapped(("T-2",))
        r, _ = one(d, t)
        self.assertEqual(r["progress"]["pct"], 0.0)
        self.assertTrue(D._progress_cell(r).startswith("0.0%"))

    def test_planning_tasks_are_shown_not_counted(self):
        d, t = mapped(("T-1", "P-9"))
        r, p = one(d, t)
        self.assertEqual(p, [])
        self.assertEqual((r["progress"]["pct"], r["progress"]["mapped_weight"], r["progress"]["scope"]), (100.0, 3, "baselined"))
        self.assertEqual((r["planning_tasks"], r["planning_est_weight"]), (["P-9"], 4))
        cell = D._progress_cell(r)
        self.assertIn("100.0% of baselined scope", cell)
        self.assertIn("1 required planning tasks, not counted (est. weight 4)", cell)

    def test_only_planning_tasks_means_no_baselined_weight(self):
        d, t = mapped(("P-9",))
        r, _ = one(d, t)
        self.assertEqual((r["progress"]["pct"], r["mapping_state"]), (None, "MAPPED"))
        self.assertIn("no baselined weight yet", D._progress_cell(r))

    def test_ready_is_blocked_by_uncredited_task(self):
        d, t = mapped(("T-1", "T-2"), readiness="READY")
        r, _ = one(d, t, waivers=WAIVER)
        self.assertEqual(r["readiness_declared"], "READY")
        self.assertEqual(r["readiness_effective"], "READY_BLOCKED")
        self.assertTrue(any("T-2" in b and "no credit" in b for b in r["ready_blockers"]))

    def test_ready_blocked_by_unbaselined_task_is_a_validation_problem_and_invalid(self):
        d, t = mapped(("T-1", "P-9"), readiness="READY")
        r, p = one(d, t)
        self.assertEqual(r["mapping_state"], "INVALID")
        self.assertTrue(any("not baselined" in x for x in p))

    def test_ready_when_everything_is_credited_and_upstream_closed(self):
        d, t = mapped(("T-1",), readiness="READY")
        r, _ = one(d, t, c=status((True, True, True)))
        self.assertEqual((r["readiness_effective"], r["ready_blockers"]), ("READY", []))

    def test_upstream_open_blocks_ready_unless_the_exact_pair_is_waived(self):
        d, t = mapped(("T-1",), readiness="READY")
        d["mapping"]["upstream_milestones"] = ["V2-M0"]
        d["mapping"]["target_milestone"] = "V2-M1"
        d["mapping"]["mapping_hash"] = D.mapping_hash(d["id"], d["kind"], d["mapping"])
        t = {"D-900": f"| D-900 | {d['mapping']['mapping_hash']} |"}
        c = status((True, True, True))
        c["v2_plan"]["milestones"][0]["closed"] = False          # V2-M0 open
        r, _ = one(d, t, c=c)
        self.assertEqual(r["readiness_effective"], "READY_BLOCKED")
        self.assertTrue(any("no waiver covers V2-M1 after V2-M0" in b for b in r["ready_blockers"]))
        r, _ = one(d, t, c=c, waivers=WAIVER)
        self.assertEqual(r["readiness_effective"], "READY")
        r, _ = one(d, t, c=c, waivers={("V2-M2", "V2-M0"): {}, ("V2-M1", "V2-M5"): {}})   # a different pair does not apply
        self.assertEqual(r["readiness_effective"], "READY_BLOCKED")

    def test_the_tool_never_promotes_readiness(self):
        for declared in ("NOT_ASSESSED", "NOT_READY", "HOLD", "CONDITIONAL"):
            d, t = mapped(("T-1",), readiness=declared)
            r, _ = one(d, t, c=status((True, True, True)), waivers=WAIVER)
            self.assertEqual(r["readiness_effective"], declared, declared)

    def test_conditional_is_not_blocked_by_the_guardrail(self):
        d, t = mapped(("T-1", "T-2"), readiness="CONDITIONAL")
        r, _ = one(d, t)
        self.assertEqual(r["readiness_effective"], "CONDITIONAL")
        self.assertTrue(r["ready_blockers"])

    def test_credit_withheld_by_commit_gap_is_flagged_only_for_approved_affected_tasks(self):
        d, t = mapped(("T-1", "T-2", "T-3"))
        imp = impact(**{"T-1": "CURRENT", "T-2": "AFFECTED", "T-3": "SOURCE_EXCLUDED"})
        r, _ = one(d, t, imp=imp, approved=("T-2",))
        self.assertEqual(r["credit_withheld_by_commit_gap"], ["T-2"])     # T-3 has no approval, so currency is not why it lacks credit
        self.assertIn("credit withheld by commit-gap: 1 task(s)", D._progress_cell(r))
        r, _ = one(d, t, imp=imp, approved=())
        self.assertEqual(r["credit_withheld_by_commit_gap"], [])

    def test_withheld_credit_is_visible_in_blockers(self):
        d, t = mapped(("T-2",), readiness="READY")
        r, _ = one(d, t, imp=impact(**{"T-2": "AFFECTED"}), waivers=WAIVER)
        self.assertTrue(any("withheld by the commit-gap rule" in b for b in r["ready_blockers"]))

    def test_invalid_demo_shows_no_figures_and_is_not_blocked(self):
        d, t = mapped(("T-1",))
        d["mapping"]["mapping_hash"] = "0" * 64
        r, p = one(d, t)
        self.assertEqual((r["mapping_state"], r["readiness_effective"], r["progress"]), ("INVALID", "INVALID", None))
        self.assertTrue(p)
        self.assertNotEqual(r["readiness_effective"], "READY_BLOCKED")

    def test_unknown_milestone_is_a_problem(self):
        d, t = mapped(("T-1",))
        d["mapping"]["upstream_milestones"] = ["V2-M7"]
        d["mapping"]["mapping_hash"] = D.mapping_hash(d["id"], d["kind"], d["mapping"])
        t = {"D-900": f"| D-900 | {d['mapping']['mapping_hash']} |"}
        r, p = one(d, t)
        self.assertEqual(r["mapping_state"], "INVALID")
        self.assertTrue(any("V2-M7 is not in the V2 milestone plan" in x for x in p))

    def test_other_demos_are_unaffected_by_an_invalid_one(self):
        good, t = mapped(("T-1",))
        bad = demo(id="SW-DEMO-02", readiness="DONE")
        out = D.summarize(reg(good, bad), status(), BASE, {}, t, {}, {}, set())
        self.assertEqual([r["mapping_state"] for r in out["demos"]], ["MAPPED", "INVALID"])

    def test_structural_failure_gives_no_rows(self):
        self.assertEqual(D.summarize({"schema_version": 9}, status(), BASE, {}, None, {}, {}, set())["demos"], [])


class Rendering(unittest.TestCase):
    def c(self, *demos, problems=()):
        return {"demo_register": {"demos": list(demos), "problems": list(problems)}}

    def test_absent_register_renders_nothing(self):
        self.assertEqual(D.view_lines({}), [])
        self.assertEqual(D.detail_lines({}), [])

    def test_empty_register_message(self):
        text = "\n".join(D.view_lines(self.c()))
        self.assertIn("## Demos", text)
        self.assertIn("No demos are registered", text)

    def test_sections_split_by_kind_and_show_not_mapped(self):
        sw, _ = one(demo(), None)
        hw, _ = one(demo(id="HW-DEMO-01", kind="hardware", readiness="HOLD"), None)
        text = "\n".join(D.view_lines(self.c(sw, hw)))
        self.assertIn("### Software demos", text)
        self.assertIn("### Hardware demos", text)
        self.assertIn("| HW-DEMO-01 Sample | NOT_MAPPED | HOLD | NOT_STARTED |", text)

    def test_empty_kind_says_none_registered(self):
        sw, _ = one(demo(), None)
        self.assertIn("None registered.", "\n".join(D.view_lines(self.c(sw))))

    def test_ready_blocked_and_problem_count_are_shown(self):
        d, t = mapped(("T-1", "T-2"), readiness="READY")
        r, _ = one(d, t, waivers=WAIVER)
        text = "\n".join(D.view_lines(self.c(r, problems=["x"])))
        self.assertIn("READY_BLOCKED (", text)
        self.assertIn("1 problem(s)", text)

    def test_detail_has_hash_decision_blockers_and_task_table(self):
        d, t = mapped(("T-1", "T-2", "P-9"))
        r, _ = one(d, t, imp=impact(**{"T-1": "CURRENT"}))
        text = "\n".join(D.detail_lines(self.c(r)))
        self.assertIn(d["mapping"]["mapping_hash"], text)
        self.assertIn("approved by D-900", text)
        self.assertIn("| T-1 | 3 | yes | CURRENT |", text)
        self.assertIn("| P-9 | planning, not counted | no | n/a |", text)

    def test_generated_text_is_deterministic(self):
        d, t = mapped(("T-1", "T-2"))
        r1, _ = one(d, t)
        r2, _ = one(copy.deepcopy(d), t)
        self.assertEqual(D.view_lines(self.c(r1)), D.view_lines(self.c(r2)))


class Integration(unittest.TestCase):
    """Run the real consolidator on a scratch copy of the repo: the register must never change credit or program status."""

    @classmethod
    def setUpClass(cls):
        cls.td = tempfile.TemporaryDirectory()
        cls.r = Path(cls.td.name) / "repo"
        cls.r.mkdir()
        for sub in ("tools", "schema", "v2", "sources", "examples"):
            if (ROOT / sub).exists():
                shutil.copytree(ROOT / sub, cls.r / sub, ignore=shutil.ignore_patterns("__pycache__", "history"))

    @classmethod
    def tearDownClass(cls):
        cls.td.cleanup()

    def run_status(self, *extra):
        p = subprocess.run([sys.executable, str(self.r / "tools/consolidate_status.py"), "--sources-dir", "sources", *extra],
                           capture_output=True, text=True, cwd=self.r)
        return p.returncode, p.stderr

    def status_json(self):
        return json.loads((self.r / "v2/tracking/consolidated_status.json").read_text(encoding="utf-8"))

    def write_register(self, data):
        (self.r / "v2/tracking/demo_register.json").write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")

    def credited_ids(self, c, n):
        return [t["task_id"] for t in c["tasks"] if t["credit"]][:n]

    def with_decision(self, text):
        dec = self.r / "v2/DECISIONS.md"
        orig = dec.read_text(encoding="utf-8")
        dec.write_text(orig.rstrip("\n") + "\n" + text + "\n", encoding="utf-8")
        return orig

    def test_register_never_changes_credit_progress_or_errors(self):
        self.write_register(reg())
        rc0, _ = self.run_status()
        self.assertEqual(rc0, 0)
        c0 = self.status_json()
        ids = self.credited_ids(c0, 2)
        self.assertEqual(len(ids), 2, "the repo needs two credited tasks for this test")
        milestone = c0["v2_plan"]["milestones"][0]["id"]
        d = demo(readiness="NOT_READY")
        d["mapping"] = {"mapping_version": 1, "target_milestone": milestone, "required_tasks": ids,
                        "upstream_milestones": [], "approved_by_decision": "D-99999", "mapping_hash": ""}
        d["mapping"]["mapping_hash"] = D.mapping_hash(d["id"], d["kind"], d["mapping"])
        orig = self.with_decision(f"| D-99999 | test mapping {d['mapping']['mapping_hash']} | t | t | Accepted |")
        try:
            self.write_register(reg(d))
            rc1, err = self.run_status()
            self.assertEqual(rc1, 0, err)
            c1 = self.status_json()
        finally:
            (self.r / "v2/DECISIONS.md").write_text(orig, encoding="utf-8")
        for k in ("progress", "tasks", "errors", "by_workstream", "by_milestone", "gates", "measures"):
            self.assertEqual(c0[k], c1[k], k)
        self.assertEqual(c0["status_facts"], c1["status_facts"])
        row = c1["demo_register"]["demos"][0]
        self.assertEqual(row["mapping_state"], "MAPPED")
        self.assertEqual(row["progress"]["pct"], 100.0)
        self.assertEqual(set(c1["currency_impact"]["tasks"]), {t["task_id"] for t in c1["tasks"]})
        view = (self.r / "v2/tracking/STATUS_VIEW.md").read_text(encoding="utf-8")
        self.assertIn("| SW-DEMO-01 Sample | 100.0% (", view)
        self.assertIn(d["mapping"]["mapping_hash"], (self.r / "v2/tracking/STATUS_DETAIL.md").read_text(encoding="utf-8"))

    def test_invalid_register_fails_the_run_but_not_the_program_status(self):
        self.write_register(reg())
        self.run_status()
        c0 = self.status_json()
        self.write_register(reg(demo(readiness="DONE")))
        rc, err = self.run_status()
        self.assertEqual(rc, 1)
        self.assertIn("ERROR: demo_register:", err)
        c1 = self.status_json()
        self.assertEqual((c0["progress"], c0["errors"], c0["tasks"]), (c1["progress"], c1["errors"], c1["tasks"]))
        self.assertEqual(c1["demo_register"]["demos"][0]["mapping_state"], "INVALID")
        self.write_register("{broken")
        rc, err = self.run_status()
        self.assertEqual(rc, 1)
        self.assertIn("not valid JSON", err)

    def test_check_mode_detects_demo_drift_and_is_deterministic(self):
        self.write_register(reg())
        self.run_status()
        self.assertEqual(self.run_status("--check")[0], 0)
        self.write_register(reg(demo()))
        self.assertEqual(self.run_status("--check")[0], 4)
        self.run_status()
        self.assertEqual(self.run_status("--check")[0], 0)
        self.write_register(reg())
        self.run_status()

    def test_currency_impact_states_cover_every_task(self):
        self.write_register(reg())
        self.run_status()
        ci = self.status_json()["currency_impact"]
        self.assertEqual(ci["rule"], "commit-gap")
        states = {v["state"] for v in ci["tasks"].values()}
        self.assertTrue(states <= {"CURRENT", "AFFECTED", "SOURCE_EXCLUDED", "NO_REPORT", "NOT_IN_REPORT"}, states)

    def test_compute_never_reads_the_register(self):
        src = (ROOT / "tools/consolidate_status.py").read_text(encoding="utf-8")
        body = src.split("def compute(")[1].split("\ndef rollup(")[0]
        self.assertNotIn("demo", body.lower())
        self.assertNotIn("currency_impact", body)


if __name__ == "__main__":
    unittest.main()
