#!/usr/bin/env python3
"""Deliverable kind of each baseline task (Owner decision Q-OD-03, option 2a, 2026-12-19).

Input: v2/tracking/deliverable_kinds.json (schema: schema/deliverable_kinds.schema.json).

One value per task, ordered record < specification < software < integration < hardware: the highest level that the
task's own acceptance criteria require. The kind says what a task delivers. It is kept apart from execution, evidence,
acceptance, credit and release readiness: nothing in the status pipeline reads it for any of those.

  deliverable_kind.py            validate the committed file against the baseline and print a summary
Exit 0 ok | 1 invalid. Standard library only.
"""
import json
import sys
from pathlib import Path

FILE = "v2/tracking/deliverable_kinds.json"
KINDS = ("record", "specification", "software", "integration", "hardware")
_TASK_KEYS = {"kind", "basis", "owner_review", "question", "owner_decision", "provisional"}


def validate(doc, baseline_ids):
    """Return a list of errors: every baseline task has exactly one valid kind, and nothing else is listed."""
    errs = []
    if not isinstance(doc, dict):
        return ["the document is not an object"]
    if list(doc.get("kinds") or []) != list(KINDS):
        errs.append(f"kinds must be exactly {list(KINDS)} in that order")
    tasks = doc.get("tasks")
    if not isinstance(tasks, dict):
        return errs + ["tasks must be an object keyed by task id"]
    base = set(baseline_ids)
    for tid in sorted(base - set(tasks)):
        errs.append(f"{tid}: baseline task has no deliverable kind")
    for tid in sorted(set(tasks) - base):
        errs.append(f"{tid}: not a baseline task")
    for tid, e in sorted(tasks.items()):
        if not isinstance(e, dict):
            errs.append(f"{tid}: entry is not an object")
            continue
        if e.get("kind") not in KINDS:
            errs.append(f"{tid}: kind {e.get('kind')!r} is not one of {list(KINDS)}")
        if not isinstance(e.get("basis"), str) or not e["basis"].strip():
            errs.append(f"{tid}: basis is missing")
        if not isinstance(e.get("owner_review"), bool):
            errs.append(f"{tid}: owner_review must be true or false")
        elif e["owner_review"] and not (isinstance(e.get("question"), str) and e["question"].strip()):
            errs.append(f"{tid}: owner_review is true but no question is given")
        if "owner_decision" in e and not (isinstance(e["owner_decision"], str) and e["owner_decision"].strip()):
            errs.append(f"{tid}: owner_decision must be a non-empty string")
        if "provisional" in e and not isinstance(e["provisional"], bool):
            errs.append(f"{tid}: provisional must be true or false")
        if e.get("provisional") and not e.get("owner_review"):
            errs.append(f"{tid}: a provisional kind keeps owner_review true until its criteria are approved")
        extra = set(e) - _TASK_KEYS
        if extra:
            errs.append(f"{tid}: unknown keys {sorted(extra)}")
    return errs


def summary(doc):
    """Counts per kind and the tasks whose kind waits for the Owner's review."""
    tasks = doc["tasks"]
    return {"decision": doc.get("decision"),
            "counts": {k: sum(1 for e in tasks.values() if e["kind"] == k) for k in KINDS},
            "owner_review": sorted(t for t, e in tasks.items() if e["owner_review"]),
            "provisional": sorted(t for t, e in tasks.items() if e.get("provisional")),
            "by_task": {t: e["kind"] for t, e in sorted(tasks.items())}}


def main(argv=None):
    root = Path(__file__).resolve().parents[1]
    doc = json.loads((root / FILE).read_text(encoding="utf-8"))
    base = json.loads((root / "v2/tracking/baseline.json").read_text(encoding="utf-8"))
    errs = validate(doc, [t["id"] for t in base["tasks"]])
    for e in errs:
        print(f"ERROR: {e}")
    if errs:
        return 1
    s = summary(doc)
    print(", ".join(f"{k} {n}" for k, n in s["counts"].items()) + f"; {len(s['owner_review'])} wait for Owner review")
    return 0


if __name__ == "__main__":
    sys.exit(main())
