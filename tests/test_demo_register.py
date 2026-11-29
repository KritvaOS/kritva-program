"""Tests for tools/demo_register.py (display only; KRP-ENG-002). Fixtures are built here: no live counts or weights."""
import copy
import json
import re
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


if __name__ == "__main__":
    unittest.main()
