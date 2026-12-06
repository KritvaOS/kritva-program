#!/usr/bin/env python3
"""Milestone sequencing check (display and validation only; never feeds credit, the baseline, approvals or gates).

Rule: a milestone may not start while a milestone it depends on (v2/planning/milestones.json depends_on) is not closed.
A milestone has STARTED when it has accepted baseline weight or an approved plan task that is IN_PROGRESS, COMPLETE or ACCEPTED.
CLOSED means a closure record exists (v2/planning/milestones.json via the planning summary).

Result per started milestone: OK (every predecessor closed), WAIVED (an owner-approved waiver in
v2/planning/sequence_waivers.json covers every open predecessor) or VIOLATION (reported as a validation error).
Waivers are records of past, owner-approved decisions; they name the milestone, the predecessor and a decision ID.
"""
import json
import re
from pathlib import Path

MILESTONES = "v2/planning/milestones.json"
WAIVERS = "v2/planning/sequence_waivers.json"
DECISIONS = "v2/DECISIONS.md"
ACCEPTED_RE = re.compile(r"^(Accepted|Approved)\b")
DECISION_RE = re.compile(r"^D-\d+$")
STARTED_STATES = {"IN_PROGRESS", "COMPLETE", "COMPLETED", "ACCEPTED"}


def _short(mid):
    return mid.replace("V2-", "")


def _decision_rows(root):
    """Read decision rows as {decision ID: status}; malformed/non-table lines are ignored."""
    p = Path(root) / DECISIONS
    if not p.exists():
        return None
    rows = {}
    for line in p.read_text(encoding="utf-8").splitlines():
        cells = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and DECISION_RE.match(cells[0]):
            rows[cells[0]] = cells[-1]
    return rows


def load_waivers(root, approved_only=False):
    p = Path(root) / WAIVERS
    if not p.exists():
        return {}, []
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("waivers", []), list):
            return {}, [f"{WAIVERS} must contain a waivers list"]
        decisions = _decision_rows(root) if approved_only else None
        # The sequence report preserves its historical waiver classification. Demo READY checks
        # request approved_only=True so an unaccepted decision cannot satisfy D-177 readiness.
        if approved_only and decisions is None:
            return {}, []
        out, errs = {}, []
        for w in data.get("waivers", []):
            if not isinstance(w, dict) or not all(w.get(k) for k in ("milestone", "predecessor", "decision", "reason")):
                errs.append(f"waiver {w} needs milestone, predecessor, decision and reason")
                continue
            if approved_only:
                decision = w["decision"]
                if not isinstance(decision, str) or not DECISION_RE.match(decision) or decision not in decisions:
                    continue
                if not ACCEPTED_RE.match(decisions[decision]):
                    continue
            out[(w["milestone"], w["predecessor"])] = w
        return out, errs
    except (ValueError, AttributeError, OSError) as e:
        return {}, [f"{WAIVERS} is not valid: {e}"]


def check(root, c):
    """Return (rows, errors). rows: one per milestone with its dependencies; empty when plan data is missing."""
    p = Path(root) / MILESTONES
    vp = c.get("v2_plan")
    if not p.exists() or not vp:
        return [], []
    deps = {m["id"]: m.get("depends_on") or [] for m in json.loads(p.read_text(encoding="utf-8")).get("milestones", [])}
    closed = {m["id"]: bool(m.get("closed")) for m in vp["milestones"]}
    hold = {m["id"] for m in vp["milestones"] if not m.get("target_date")}
    waivers, errors = load_waivers(root)
    accepted = {}
    for k, v in (c.get("by_milestone") or {}).items():
        m = re.match(r"^(V2-M\d+)-", k)
        if m and v.get("weighted"):
            accepted[m.group(1)] = accepted.get(m.group(1), 0) + v["accepted_weight"]
    active = {("V2-" + t["milestone"]) for t in (c.get("plan_register") or {}).get("tasks", [])
              if t["status"].split(" ")[0] in STARTED_STATES}
    rows = []
    for mid in sorted(deps, key=lambda x: int(x.split("M")[-1])):
        if mid in hold:
            continue
        started = accepted.get(mid, 0) > 0 or mid in active
        open_pred = [d for d in deps[mid] if not closed.get(d, False)]
        if not started or not open_pred:
            status = "OK"
            used = []
        else:
            used = [waivers[(mid, d)] for d in open_pred if (mid, d) in waivers]
            status = "WAIVED" if len(used) == len(open_pred) else "VIOLATION"
        rows.append({"milestone": _short(mid), "depends_on": [_short(d) for d in deps[mid]], "started": started,
                     "open_predecessors": [_short(d) for d in open_pred], "status": status,
                     "waiver": sorted({w["decision"] for w in used})})
        if status == "VIOLATION":
            errors.append(f"sequence: {_short(mid)} has started while {', '.join(_short(d) for d in open_pred if (mid, d) not in waivers)} is not closed "
                          f"(close the predecessor or record an owner-approved waiver in {WAIVERS})")
    return rows, errors
