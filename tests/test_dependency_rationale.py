#!/usr/bin/env python3
"""Tests for dependency rationales in v2/planning/milestones.json: why a depends_on edge exists, kept separate from sequence waivers."""
import json, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import planning as P  # noqa: E402


def ms():
    return {x["id"]: x for x in json.loads((ROOT / "v2/planning/milestones.json").read_text())["milestones"]}


def good():
    return {"id": "V2-M7", "depends_on": ["V2-M4", "V2-M5"], "dependency_rationales": {"V2-M4": {
        "type": "TRANSITIVE_TASK_DEPENDENCY", "description": "why", "evidence": ["A-1", "B-1"], "decision_ref": "D-189", "sequence_waiver": "D-112"}}}


def register_rows():
    """{task id: (milestone, [proposed predecessor task ids])} from the plan register planning rows."""
    out = {}
    for ln in (ROOT / "v2/planning/SEVEN_REPO_PLAN_REGISTER.md").read_text().splitlines():
        c = [x.strip() for x in ln.split("|")]
        if len(c) > 13 and c[1] == "PLANNING_TASK":
            deps = re.findall(r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+", c[-2]) if c[-2].startswith("PROPOSED:") else []
            out[c[2]] = (c[4], deps)
    return out


def ancestors(graph, node):
    seen, todo = set(), list(graph.get(node, []))
    while todo:
        n = todo.pop()
        if n not in seen:
            seen.add(n)
            todo += graph.get(n, [])
    return seen


class Rules(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(P.rationale_problems([good()]), [])

    def test_absent_is_allowed(self):
        self.assertEqual(P.rationale_problems([{"id": "V2-M1", "depends_on": ["V2-M0"]}]), [])

    def test_key_must_be_a_listed_predecessor(self):
        x = good(); x["depends_on"] = ["V2-M5"]
        self.assertTrue(any("not in depends_on" in e for e in P.rationale_problems([x])))

    def test_type_description_and_decision_are_required(self):
        for k, frag in (("type", "type"), ("description", "description"), ("decision_ref", "decision_ref")):
            x = good(); del x["dependency_rationales"]["V2-M4"][k]
            self.assertTrue(any(frag in e for e in P.rationale_problems([x])), k)

    def test_task_based_types_need_two_task_ids(self):
        x = good(); x["dependency_rationales"]["V2-M4"]["evidence"] = ["A-1"]
        self.assertTrue(any("evidence" in e for e in P.rationale_problems([x])))
        x = good(); x["dependency_rationales"]["V2-M4"]["type"] = "BUSINESS_DEPENDENCY"; del x["dependency_rationales"]["V2-M4"]["evidence"]
        self.assertEqual(P.rationale_problems([x]), [])

    def test_waiver_reference_is_separate_and_must_be_a_decision(self):
        x = good(); x["dependency_rationales"]["V2-M4"]["sequence_waiver"] = "yes"
        self.assertTrue(any("sequence_waiver" in e for e in P.rationale_problems([x])))

    def test_unknown_type_is_rejected(self):
        x = good(); x["dependency_rationales"]["V2-M4"]["type"] = "WISHFUL"
        self.assertTrue(any("type" in e for e in P.rationale_problems([x])))


class Committed(unittest.TestCase):
    def setUp(self):
        self.ms, self.reg = ms(), register_rows()
        self.graph = {k: v["depends_on"] for k, v in self.ms.items()}

    def test_committed_rationales_validate(self):
        self.assertEqual(P.rationale_problems(list(self.ms.values())), [])

    def test_m7_m4_rationale_is_recorded_and_pinned(self):
        r = self.ms["V2-M7"]["dependency_rationales"]["V2-M4"]
        self.assertEqual(r["type"], "TRANSITIVE_TASK_DEPENDENCY")
        self.assertEqual(r["sequence_waiver"], "D-112")
        self.assertEqual(self.ms["V2-M7"]["depends_on"], ["V2-M4", "V2-M5"])

    def test_decision_references_exist_in_the_decision_log(self):
        log = (ROOT / "v2/DECISIONS.md").read_text()
        r = self.ms["V2-M7"]["dependency_rationales"]["V2-M4"]
        for d in (r["decision_ref"], r["sequence_waiver"]):
            self.assertTrue(re.search(rf"^\| {d} \|", log, re.M), d)

    def test_evidence_tasks_exist_and_form_a_chain_from_the_predecessor(self):
        r = self.ms["V2-M7"]["dependency_rationales"]["V2-M4"]
        ev = r["evidence"]
        for t in ev:
            self.assertIn(t, self.reg, t)
        self.assertEqual(self.reg[ev[0]][0], "M4")
        self.assertEqual(self.reg[ev[-1]][0], "M7")
        # each evidence task is reachable from the previous one through proposed task dependencies
        def reaches(src, dst, seen=None):
            seen = seen or set()
            if src == dst:
                return True
            return any(reaches(t, dst, seen | {src}) for t, (_, deps) in self.reg.items() if src in deps and t not in seen)
        for a, b in zip(ev, ev[1:]):
            self.assertTrue(reaches(a, b), f"{b} does not depend (directly or through other rows) on {a}")

    def test_the_direct_m7_m4_edge_is_load_bearing(self):
        """Without the direct edge M4 would leave M7's ancestry: M5 does not yet list M4. Removing the edge needs M5 to depend on M4 first."""
        g = dict(self.graph)
        g["V2-M7"] = [d for d in g["V2-M7"] if d != "V2-M4"]
        self.assertIn("V2-M4", ancestors(self.graph, "V2-M7"))
        if "V2-M4" not in self.graph["V2-M5"]:
            self.assertNotIn("V2-M4", ancestors(g, "V2-M7"))

    def test_m4_wording_matches_the_four_register_rows(self):
        x = self.ms["V2-M4"]
        rows = [t for t, (m, _) in self.reg.items() if m == "M4"]
        self.assertEqual(len(x["exit_conditions"]), len(rows))
        for t in rows:
            self.assertTrue(any(t in c for c in x["exit_conditions"]), t)
        self.assertNotIn("payment", " ".join(x["exit_conditions"]).lower())


if __name__ == "__main__":
    unittest.main()
