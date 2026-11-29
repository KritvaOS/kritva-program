#!/usr/bin/env python3
"""Demo register: loader, canonical mapping hash and validator (display only; KRP-ENG-002, D-177 and D-178).

v2/tracking/demo_register.json is the single machine-readable list of demos. This module only validates it.
It never feeds credit, the baseline, approvals or gates, and nothing in tools/consolidate_status.py reads it
yet (the reporting pull request adds that). It uses the standard library only.

Register shape (schema_version 1):

    {"schema_version": 1, "demos": [DEMO, ...]}

    DEMO = {"id": "SW-DEMO-01" | "HW-DEMO-01" ...,       # SW- = software, HW- = hardware
            "title": str,
            "kind": "software" | "hardware",             # must match the ID prefix
            "readiness": NOT_ASSESSED | NOT_READY | READY | CONDITIONAL | HOLD,   # owner-declared
            "execution": NOT_STARTED | IN_PROGRESS | BLOCKED | DEMONSTRATED | ACCEPTED | FAILED,
            "note": str (optional),
            "mapping": null | MAPPING}                   # null means NOT_MAPPED (never shown as 0%)

    MAPPING = {"mapping_version": int >= 1,
               "target_milestone": str,
               "required_tasks": [task ID, ...],         # baselined task IDs or valid plan-register IDs
               "upstream_milestones": [milestone ID, ...],
               "approved_by_decision": "D-nnn",          # the decision that approves this mapping
               "mapping_hash": 64 hex chars}             # canonical hash, quoted in that decision

The mapping hash is the SHA-256 of the canonical JSON (sorted keys, no spaces, UTF-8) of
{demo_id, kind, target_milestone, required_tasks (sorted), upstream_milestones (sorted), mapping_version}.
Changing the mapping changes the hash and needs a new owner decision. Readiness, execution, note and title
may change without one.

Checks (every problem is reported; none is fatal to the others):
  * structure, enums, unique IDs, ID prefix matches kind;
  * a mapping has a valid hash, an existing approving decision that quotes the hash, and known task IDs;
  * READY and CONDITIONAL need a mapping; READY is blocked while any required task is not baselined.
    (Whether a required task has credit is a reporting check and arrives with the reporting pull request.)

Usage: python3 tools/demo_register.py --check [--root DIR]    exit 0 = valid, 1 = problems
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

REGISTER = "v2/tracking/demo_register.json"
BASELINE = "v2/tracking/baseline.json"
DECISIONS = "v2/DECISIONS.md"
SCHEMA_VERSION = 1
KINDS = {"software": "SW", "hardware": "HW"}
READINESS = ("NOT_ASSESSED", "NOT_READY", "READY", "CONDITIONAL", "HOLD")
EXECUTION = ("NOT_STARTED", "IN_PROGRESS", "BLOCKED", "DEMONSTRATED", "ACCEPTED", "FAILED")
ID_RE = re.compile(r"^(SW|HW)-DEMO-\d{2}$")
DECISION_RE = re.compile(r"^D-\d+$")
HASH_RE = re.compile(r"^[0-9a-f]{64}$")
DEMO_KEYS = {"id", "title", "kind", "readiness", "execution", "note", "mapping"}
MAPPING_KEYS = {"mapping_version", "target_milestone", "required_tasks", "upstream_milestones",
                "approved_by_decision", "mapping_hash"}


def mapping_hash(demo_id, kind, mapping):
    """Canonical SHA-256 of the approved part of a mapping (see module docstring)."""
    obj = {"demo_id": demo_id, "kind": kind, "target_milestone": mapping.get("target_milestone"),
           "required_tasks": sorted(mapping.get("required_tasks") or []),
           "upstream_milestones": sorted(mapping.get("upstream_milestones") or []),
           "mapping_version": mapping.get("mapping_version")}
    text = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _str_list(v):
    return isinstance(v, list) and all(isinstance(x, str) and x for x in v)


def validate(data, baseline_task_ids, plan_task_ids=frozenset(), decision_texts=None):
    """Return a list of problem strings (empty = valid).

    baseline_task_ids: IDs in the frozen baseline. plan_task_ids: valid plan-register IDs (planning tasks that
    are not baselined). decision_texts: {"D-178": row text}; None skips the decision checks (unit tests only).
    """
    errs = []
    if not isinstance(data, dict):
        return ["register is not a JSON object"]
    for k in sorted(set(data) - {"schema_version", "demos"}):
        errs.append(f"unknown top-level key {k!r}")
    if data.get("schema_version") != SCHEMA_VERSION:
        errs.append(f"schema_version must be {SCHEMA_VERSION}")
    demos = data.get("demos")
    if not isinstance(demos, list):
        return errs + ["demos must be a list"]
    seen = set()
    for i, d in enumerate(demos):
        if not isinstance(d, dict):
            errs.append(f"demos[{i}] is not an object")
            continue
        did = d.get("id")
        tag = did if isinstance(did, str) and did else f"demos[{i}]"
        for k in sorted(set(d) - DEMO_KEYS):
            errs.append(f"{tag}: unknown key {k!r}")
        if not isinstance(did, str) or not ID_RE.match(did):
            errs.append(f"{tag}: id must look like SW-DEMO-01 or HW-DEMO-01")
        elif did in seen:
            errs.append(f"{tag}: duplicate id")
        else:
            seen.add(did)
        if not isinstance(d.get("title"), str) or not d["title"].strip():
            errs.append(f"{tag}: title is required")
        kind = d.get("kind")
        if kind not in KINDS:
            errs.append(f"{tag}: kind must be one of {sorted(KINDS)}")
        elif isinstance(did, str) and ID_RE.match(did) and did[:2] != KINDS[kind]:
            errs.append(f"{tag}: id prefix {did[:2]} does not match kind {kind}")
        if d.get("readiness") not in READINESS:
            errs.append(f"{tag}: readiness must be one of {', '.join(READINESS)}")
        if d.get("execution") not in EXECUTION:
            errs.append(f"{tag}: execution must be one of {', '.join(EXECUTION)}")
        if "note" in d and not isinstance(d["note"], str):
            errs.append(f"{tag}: note must be a string")
        if "mapping" not in d:
            errs.append(f"{tag}: mapping is required (use null for NOT_MAPPED)")
            continue
        m = d["mapping"]
        if m is None:
            if d.get("readiness") in ("READY", "CONDITIONAL"):
                errs.append(f"{tag}: readiness {d['readiness']} needs an approved mapping (NOT_MAPPED demos cannot be READY)")
            continue
        errs.extend(_validate_mapping(tag, d, m, baseline_task_ids, plan_task_ids, decision_texts))
    return errs


def _validate_mapping(tag, d, m, baseline_ids, plan_ids, decision_texts):
    errs = []
    if not isinstance(m, dict):
        return [f"{tag}: mapping must be an object or null"]
    for k in sorted(set(m) - MAPPING_KEYS):
        errs.append(f"{tag}: mapping has unknown key {k!r}")
    for k in sorted(MAPPING_KEYS - set(m)):
        errs.append(f"{tag}: mapping is missing {k!r}")
    if errs:
        return errs
    v = m["mapping_version"]
    if isinstance(v, bool) or not isinstance(v, int) or v < 1:
        errs.append(f"{tag}: mapping_version must be an integer >= 1")
    if not isinstance(m["target_milestone"], str) or not m["target_milestone"]:
        errs.append(f"{tag}: target_milestone is required")
    for k in ("required_tasks", "upstream_milestones"):
        if not _str_list(m[k]):
            errs.append(f"{tag}: {k} must be a list of non-empty strings")
        elif len(set(m[k])) != len(m[k]):
            errs.append(f"{tag}: {k} has duplicates (a task counts once per demo)")
    if not m["required_tasks"]:
        errs.append(f"{tag}: a mapping needs at least one required task (use mapping null for NOT_MAPPED)")
    if errs:
        return errs
    unbaselined = []
    for t in m["required_tasks"]:
        if t in baseline_ids:
            continue
        if t in plan_ids:
            unbaselined.append(t)
        else:
            errs.append(f"{tag}: required task {t} is neither in the baseline nor a plan-register ID")
    if unbaselined and d.get("readiness") == "READY":
        errs.append(f"{tag}: readiness READY is blocked while required tasks are not baselined: {', '.join(sorted(unbaselined))}")
    if not isinstance(m["mapping_hash"], str) or not HASH_RE.match(m["mapping_hash"]):
        errs.append(f"{tag}: mapping_hash must be 64 lowercase hex characters")
    else:
        want = mapping_hash(d.get("id"), d.get("kind"), m)
        if m["mapping_hash"] != want:
            errs.append(f"{tag}: mapping_hash does not match the mapping (expected {want}); a changed mapping needs a new owner decision")
    dec = m["approved_by_decision"]
    if not isinstance(dec, str) or not DECISION_RE.match(dec):
        errs.append(f"{tag}: approved_by_decision must look like D-178")
    elif decision_texts is not None:
        if dec not in decision_texts:
            errs.append(f"{tag}: approving decision {dec} is not in {DECISIONS}")
        elif isinstance(m["mapping_hash"], str) and m["mapping_hash"] not in decision_texts[dec]:
            errs.append(f"{tag}: approving decision {dec} does not quote the mapping hash")
    return errs


def load_register(root):
    return json.loads((Path(root) / REGISTER).read_text(encoding="utf-8"))


def baseline_task_ids(root):
    b = json.loads((Path(root) / BASELINE).read_text(encoding="utf-8"))
    return {t["id"] for t in b["tasks"]}


def decision_rows(root):
    """{"D-178": full row text} for every `| D-n |` row in v2/DECISIONS.md."""
    out = {}
    for line in (Path(root) / DECISIONS).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\| (D-\d+) \|", line)
        if m:
            out[m.group(1)] = line
    return out


def check(root, plan_task_ids=frozenset()):
    """Validate the committed register against the committed baseline and decisions. Returns problems."""
    try:
        data = load_register(root)
    except FileNotFoundError:
        return [f"{REGISTER} is missing"]
    except ValueError as e:
        return [f"{REGISTER} is not valid JSON: {e}"]
    return validate(data, baseline_task_ids(root), plan_task_ids, decision_rows(root))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Validate the demo register (display only).")
    ap.add_argument("--check", action="store_true", help="validate v2/tracking/demo_register.json")
    ap.add_argument("--root", default=".", help="repository root (default: current directory)")
    a = ap.parse_args(argv)
    if not a.check:
        ap.print_help()
        return 2
    problems = check(a.root)
    for p in problems:
        print(f"PROBLEM: {p}")
    print(f"demo_register: {'FAIL' if problems else 'OK'} ({len(problems)} problem(s))")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
