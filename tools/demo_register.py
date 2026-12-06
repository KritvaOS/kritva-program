#!/usr/bin/env python3
"""Demo register: loader, canonical mapping hash, validator and display summary (display only; KRP-ENG-002, D-177, D-178).

v2/tracking/demo_register.json is the single machine-readable list of demos. This module validates it and
turns it into the Software Demo and Hardware Demo sections of STATUS_VIEW.md and STATUS_DETAIL.md.
tools/consolidate_status.py calls summarize() AFTER compute(); compute() never reads the register, so the
register cannot change credit, the baseline, approvals, gates or the program percentage. Standard library only.

Register shape (schema_version 1):

    {"schema_version": 1, "demos": [DEMO, ...]}

    DEMO = {"id": "SW-DEMO-01" | "HW-DEMO-01" ...,       # SW- = software, HW- = hardware
            "title": str,
            "kind": "software" | "hardware",             # must match the ID prefix
            "readiness": NOT_ASSESSED | NOT_READY | READY | CONDITIONAL | HOLD,   # owner-declared
            "execution": NOT_STARTED | IN_PROGRESS | BLOCKED | DEMONSTRATED | ACCEPTED | FAILED,
            "note": str (optional),
            "readiness_review": REVIEW (required to declare software READY),
            "mapping": null | MAPPING}                   # null means NOT_MAPPED (never shown as 0%)

    REVIEW = {reviewed_by, reviewed_at, integration_check, demo_entry_check, evidence, open_blockers}.
    Each check is {status: PASS, evidence: non-empty reference, revision: full 40-hex commit SHA};
    evidence is a non-empty list of {reference, revision}; open_blockers must be explicitly empty.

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

Reporting (summarize): dependency progress is accepted baseline weight over mapped baseline weight, or NOT_MAPPED
(never 0%). Readiness is owner-declared; the tool may block READY (READY_BLOCKED) when a required task is unbaselined
or has no credit, when a mapped baseline task is absent from consolidated records, when a software READY review is incomplete, or when an upstream milestone is open without a validated waiver for that exact milestone/predecessor pair.
It never promotes a readiness value. A demo with structural problems is INVALID (not BLOCKED) and shows no figures;
those problems are reported separately from the program errors.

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
DEMO_KEYS = {"id", "title", "kind", "readiness", "execution", "note", "mapping", "readiness_review"}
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


def _ready_review_blockers(d):
    """Fail closed on missing software READY attestation, checks, evidence revisions or open blockers."""
    review = d.get("readiness_review")
    if not isinstance(review, dict):
        return ["software READY requires a readiness_review record"]
    blockers = []
    if not isinstance(review.get("reviewed_by"), str) or not review["reviewed_by"].strip():
        blockers.append("readiness_review reviewed_by is missing")
    if not isinstance(review.get("reviewed_at"), str) or not review["reviewed_at"].strip():
        blockers.append("readiness_review reviewed_at is missing")
    for key, label in (("integration_check", "integration"), ("demo_entry_check", "demo-entry")):
        check = review.get(key)
        if not isinstance(check, dict):
            blockers.append(f"{label} check is missing")
            continue
        if check.get("status") != "PASS":
            blockers.append(f"{label} check is not PASS")
        if not isinstance(check.get("evidence"), str) or not check["evidence"].strip():
            blockers.append(f"{label} check evidence reference is missing")
        if not isinstance(check.get("revision"), str) or not re.fullmatch(r"[0-9a-fA-F]{40}", check["revision"]):
            blockers.append(f"{label} check revision must be a full 40-character commit SHA")
    evidence = review.get("evidence")
    if not isinstance(evidence, list) or not evidence:
        blockers.append("readiness evidence references are missing")
    else:
        for i, item in enumerate(evidence):
            if not isinstance(item, dict) or not isinstance(item.get("reference"), str) or not item["reference"].strip():
                blockers.append(f"readiness evidence item {i + 1} has no reference")
            if not isinstance(item, dict) or not isinstance(item.get("revision"), str) or not re.fullmatch(r"[0-9a-fA-F]{40}", item["revision"]):
                blockers.append(f"readiness evidence item {i + 1} has no full 40-character revision")
    open_blockers = review.get("open_blockers")
    if not isinstance(open_blockers, list):
        blockers.append("readiness_review must explicitly declare open_blockers as a list")
    else:
        blockers.extend(f"open blocker: {b}" for b in open_blockers if isinstance(b, str) and b.strip())
        if any(not isinstance(b, str) or not b.strip() for b in open_blockers):
            blockers.append("readiness_review contains an invalid open blocker entry")
    return blockers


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
        else:
            if isinstance(m["mapping_hash"], str) and m["mapping_hash"] not in decision_texts[dec]:
                errs.append(f"{tag}: approving decision {dec} does not quote the mapping hash")
            status = decision_status(decision_texts[dec])
            if not ACCEPTED_RE.match(status):
                errs.append(f"{tag}: approving decision {dec} is not marked Accepted or Approved (status: {status[:60] or 'none'})")
    return errs


ACCEPTED_RE = re.compile(r"^(Accepted|Approved)\b")


def decision_status(row):
    """The status cell (last cell) of a decision row; empty when the row has none."""
    cells = row.rstrip().rstrip("|").rsplit("|", 1)
    return cells[-1].strip() if len(cells) == 2 else ""


# ---- display summary ---------------------------------------------------------------------------------

NO_CREDIT_STATES = ("AFFECTED", "SOURCE_EXCLUDED")


def _pct(accepted, total):
    return None if not total else round(100.0 * accepted / total, 1)


def _ms_num(mid):
    m = re.match(r"^V2-M(\d+)$", mid or "")
    return int(m.group(1)) if m else None


def _allocation(program_milestone, target):
    """Where the task's program milestone sits relative to the demo's target milestone."""
    a, b = _ms_num(program_milestone), _ms_num(target)
    if a is None or b is None:
        return "UNKNOWN"
    return "AFTER_TARGET" if a > b else ("AT_TARGET" if a == b else "BEFORE_TARGET")


def _task_row(tid, tasks, impact, pm=None, target=None):
    t = tasks[tid]
    st = (impact.get("tasks") or {}).get(tid, {}).get("state")
    rm = t.get("milestone_id")
    prog = (pm or {}).get(rm)
    prog = prog if prog and prog != "-" else None
    return {"id": tid, "title": t.get("title"), "workstream": t.get("workstream_id"), "repo_milestone": rm,
            "program_milestone": prog, "allocation": _allocation(prog, target),
            "weight": t.get("weight"), "credit": bool(t.get("credit")), "currency": st}


def _matrix(trows):
    """Roll-up by repository and repository milestone (derived from the baseline task rows; never stored in the register)."""
    groups = {}
    for t in trows:
        g = groups.setdefault((t["workstream"] or "?", t["repo_milestone"] or "?"),
                              {"workstream": t["workstream"], "repo_milestone": t["repo_milestone"],
                               "program_milestone": t["program_milestone"], "allocation": t["allocation"],
                               "tasks": [], "weight": 0, "credited_weight": 0})
        g["tasks"].append(t["id"])
        g["weight"] += t["weight"] or 0
        g["credited_weight"] += (t["weight"] or 0) if t["credit"] else 0
    return [dict(g, tasks=sorted(g["tasks"])) for _k, g in sorted(groups.items())]


def summarize(data, c, baseline_ids, plan_rows, decision_texts, waivers, impact, approved_ids):
    """Display summary of the register. Pure: reads its inputs, writes nothing, never touches credit.

    c: the consolidated status (needs c["tasks"]; uses c["v2_plan"] milestones when present).
    plan_rows: {planning task ID: {"weight": int}} (estimated weight only; never counted).
    waivers: {(milestone, predecessor): waiver} from tools/sequence_check.load_waivers.
    impact: c["currency_impact"] ({} under the age rule). approved_ids: task IDs with an approval record.
    Returns {"demos": [...], "problems": [...]}.
    """
    problems = validate(data, baseline_ids, frozenset(plan_rows), decision_texts)
    if not isinstance(data, dict) or not isinstance(data.get("demos"), list):
        return {"demos": [], "problems": problems}
    tasks = {t["task_id"]: t for t in c.get("tasks", [])}
    closed = {m["id"]: bool(m.get("closed")) for m in (c.get("v2_plan") or {}).get("milestones", [])}
    pm = {r.get("milestone"): r.get("program_milestone") for r in (c.get("milestone_alignment") or []) if isinstance(r, dict)}
    rows = []
    for d in data["demos"]:
        if not isinstance(d, dict):
            continue
        did = d.get("id") if isinstance(d.get("id"), str) else "?"
        mine = [p for p in problems if p.startswith(f"{did}:")]
        m = d.get("mapping") if isinstance(d.get("mapping"), dict) else None
        if m is not None and isinstance(m.get("required_tasks"), list):
            for tid in m["required_tasks"]:
                if tid in baseline_ids and tid not in tasks:
                    problem = f"{did}: required baseline task {tid} is missing from consolidated task records"
                    mine.append(problem)
                    problems.append(problem)
        if m is not None and closed and not mine:
            for mid in [m.get("target_milestone")] + list(m.get("upstream_milestones") or []):
                if mid not in closed:
                    mine.append(f"{did}: milestone {mid} is not in the V2 milestone plan")
            problems.extend(p for p in mine if p not in problems)
        row = {"id": did, "title": d.get("title"), "kind": d.get("kind"), "execution": d.get("execution"),
               "readiness_declared": d.get("readiness"), "readiness_effective": d.get("readiness"),
               "note": d.get("note"), "mapping_state": "NOT_MAPPED", "mapping": None, "progress": None,
               "planning_tasks": [], "planning_est_weight": 0, "tasks": [], "matrix": [], "milestone_context": None,
               "credit_withheld_by_commit_gap": [],
               "ready_blockers": [], "problems": mine}
        if "readiness_review" in d:
            row["readiness_review"] = d["readiness_review"]
        if mine:
            row.update(mapping_state="INVALID", readiness_effective="INVALID")
            rows.append(row)
            continue
        if m is None:
            rows.append(row)
            continue
        base_t = [t for t in m["required_tasks"] if t in tasks]
        plan_t = [t for t in m["required_tasks"] if t not in tasks]
        trows = [_task_row(t, tasks, impact, pm, m["target_milestone"]) for t in base_t]
        total = sum(t["weight"] or 0 for t in trows)
        acc = sum(t["weight"] or 0 for t in trows if t["credit"])
        withheld = [t["id"] for t in trows if not t["credit"] and t["currency"] in NO_CREDIT_STATES and t["id"] in approved_ids]
        blockers = [f"{t} is not baselined" for t in plan_t]
        for t in trows:
            if not t["credit"]:
                why = "its credit is withheld by the commit-gap rule" if t["id"] in withheld else "it has no credit"
                blockers.append(f"{t['id']}: {why}")
        if not closed:  # fail closed: without milestone data, upstream closure cannot be verified
            blockers.append("V2 milestone data is missing, so upstream milestone closure cannot be verified")
        for up in m["upstream_milestones"]:
            if closed and not closed.get(up, False) and (m["target_milestone"], up) not in waivers:
                blockers.append(f"{up} is not closed and no waiver covers {m['target_milestone']} after {up}")
        row.update(mapping_state="MAPPED",
                   mapping={"mapping_version": m["mapping_version"], "target_milestone": m["target_milestone"],
                            "upstream_milestones": list(m["upstream_milestones"]), "mapping_hash": m["mapping_hash"],
                            "approved_by_decision": m["approved_by_decision"]},
                   progress={"pct": _pct(acc, total), "accepted_weight": acc, "mapped_weight": total,
                             "baselined_tasks": len(base_t), "credited_tasks": sum(1 for t in trows if t["credit"]),
                             "scope": "baselined" if plan_t else "all",
                             "tasks_after_target": sum(1 for t in trows if t["allocation"] == "AFTER_TARGET"),
                             "tasks_allocation_unknown": sum(1 for t in trows if t["allocation"] == "UNKNOWN")},
                   planning_tasks=sorted(plan_t),
                   planning_est_weight=sum(int((plan_rows.get(t) or {}).get("weight") or 0) for t in plan_t),
                   tasks=trows, matrix=_matrix(trows), credit_withheld_by_commit_gap=sorted(withheld), ready_blockers=blockers)
        if d.get("readiness") == "READY" and d.get("kind") == "software":
            blockers.extend(_ready_review_blockers(d))
        if d.get("readiness") == "READY" and blockers:
            row["readiness_effective"] = "READY_BLOCKED"
            row["ready_blockers"] = blockers
        rows.append(row)
    return {"demos": rows, "problems": sorted(problems)}


def _ctx(mid, idx):
    key = mid[3:] if isinstance(mid, str) and mid.startswith("V2-") else mid
    m = idx.get(key)
    if not m:
        return {"milestone": mid, "known": False}
    share = m.get("share")
    return {"milestone": mid, "known": True, "share": None if share is None else round(share, 1),
            "accepted": m.get("accepted"), "total": m.get("total"), "health": m.get("health"), "execution": m.get("execution")}


def add_milestone_context(c):
    """Attach target and upstream milestone progress to each mapped demo row (display only; run after the schedule is computed)."""
    dr = c.get("demo_register")
    if not dr:
        return
    idx = {m.get("milestone"): m for m in ((c.get("schedule") or {}).get("milestones") or []) if isinstance(m, dict)}
    for r in dr["demos"]:
        mp = r.get("mapping")
        if r.get("mapping_state") == "MAPPED" and mp:
            r["milestone_context"] = {"target": _ctx(mp["target_milestone"], idx),
                                      "upstream": [_ctx(u, idx) for u in mp["upstream_milestones"]]}


def _ctx_text(x):
    if not x["known"]:
        return f"{x['milestone']}: no milestone data"
    sh = "n/a" if x["share"] is None else f"{x['share']}%"
    return f"{x['milestone']} {sh} ({x['accepted']}/{x['total']} weight, {x['health']})"


def _context_cell(r):
    mc = r.get("milestone_context")
    if not mc:
        return "n/a"
    cell = "target " + _ctx_text(mc["target"])
    if mc["upstream"]:
        cell += "; upstream " + ", ".join(_ctx_text(u) for u in mc["upstream"])
    n = (r.get("progress") or {}).get("tasks_after_target") or 0
    if n:
        cell += f"; {n} mapped task(s) allocated after the target milestone"
    return cell


def _progress_cell(r):
    if r["mapping_state"] == "NOT_MAPPED":
        return "NOT_MAPPED"
    if r["mapping_state"] == "INVALID":
        return "INVALID (see problems)"
    p = r["progress"]
    if p["pct"] is None:
        cell = f"no baselined weight yet ({p['baselined_tasks']} baselined tasks)"
    else:
        cell = f"{p['pct']}% ({p['accepted_weight']}/{p['mapped_weight']} weight)"
        if p["scope"] == "baselined":
            cell = cell.replace("%", "% of baselined scope", 1)
    if r["planning_tasks"]:
        cell += (f"; {len(r['planning_tasks'])} required planning tasks, not counted "
                 f"(est. weight {r['planning_est_weight']})")
    if r["credit_withheld_by_commit_gap"]:
        cell += f"; credit withheld by commit-gap: {len(r['credit_withheld_by_commit_gap'])} task(s)"
    return cell


def view_lines(c):
    """Software Demo and Hardware Demo sections (empty when the register is absent)."""
    dr = c.get("demo_register")
    if dr is None:
        return []
    L = ["", "## Demos", "",
         "Display only (D-177). Mapped baselined scope is accepted baseline task weight over mapped baseline task weight: it is not "
         "demo readiness and not milestone completion, and it never changes the V2 program percentage. Milestone context shows how "
         "complete the demo's target and upstream milestones are. NOT_MAPPED means no approved mapping exists and is not 0%. "
         "Readiness is declared by the owner; the tool can only block READY. Detail: STATUS_DETAIL.md."]
    if not dr["demos"] and not dr["problems"]:
        return L + ["", "No demos are registered in v2/tracking/demo_register.json."]
    for kind, title in (("software", "Software demos"), ("hardware", "Hardware demos")):
        rows = [r for r in dr["demos"] if r["kind"] == kind]
        L += ["", f"### {title}", ""]
        if not rows:
            L.append("None registered.")
            continue
        L += ["| Demo | Mapped baselined scope | Milestone context | Readiness | Execution |", "|---|---|---|---|---|"]
        for r in rows:
            rd = r["readiness_effective"]
            if rd == "READY_BLOCKED":
                rd = f"READY_BLOCKED ({len(r['ready_blockers'])} blocker(s))"
            L.append(f"| {r['id']} {r['title']} | {_progress_cell(r)} | {_context_cell(r)} | {rd} | {r['execution']} |")
    if dr["problems"]:
        L += ["", f"Demo register: {len(dr['problems'])} problem(s), shown in STATUS_DETAIL.md."]
    return L


def detail_lines(c):
    dr = c.get("demo_register")
    if dr is None:
        return []
    L = ["", "## Demo register (generated)", "",
         "Source: v2/tracking/demo_register.json. Each mapping is an owner-approved record bound to a canonical hash quoted in the "
         "approving decision. A task counts once per demo. Planning tasks never count toward progress. INVALID is a register "
         "problem, not a BLOCKED demo."]
    for r in dr["demos"]:
        L += ["", f"### {r['id']} {r['title']} ({r['kind']})", "",
              f"- Mapped baselined scope: {_progress_cell(r)}",
              f"- Milestone context: {_context_cell(r)}",
              f"- Readiness: declared {r['readiness_declared']}, effective {r['readiness_effective']}",
              f"- Execution: {r['execution']}"]
        if r["note"]:
            L.append(f"- Note: {r['note']}")
        review = r.get("readiness_review")
        if isinstance(review, dict):
            L.append(f"- Readiness review attestation: {review.get('reviewed_by') or 'reviewer not recorded'} at {review.get('reviewed_at') or 'time not recorded'}")
            for key, label in (("integration_check", "Integration"), ("demo_entry_check", "Demo-entry")):
                check = review.get(key)
                if isinstance(check, dict):
                    L.append(f"- {label} check: {check.get('status', 'not recorded')}; evidence {check.get('evidence') or 'missing'}; revision {check.get('revision') or 'missing'}")
            for item in review.get("evidence", []) if isinstance(review.get("evidence"), list) else []:
                if isinstance(item, dict):
                    L.append(f"- Readiness evidence: {item.get('reference') or 'missing'} (revision {item.get('revision') or 'missing'})")
            blockers = review.get("open_blockers")
            if isinstance(blockers, list):
                L.append(f"- Declared open blockers: {', '.join(str(x) for x in blockers) if blockers else 'none'}")
        if r["mapping"]:
            mp = r["mapping"]
            L.append(f"- Mapping: version {mp['mapping_version']}, target {mp['target_milestone']}, upstream "
                     f"{', '.join(mp['upstream_milestones']) or 'none'}, approved by {mp['approved_by_decision']}, hash {mp['mapping_hash']}")
        for b in r["ready_blockers"]:
            L.append(f"- READY blocker: {b}")
        for p in r["problems"]:
            L.append(f"- Problem: {p}")
        if r["matrix"]:
            L += ["", "Dependency matrix by repository and repository milestone (derived from the baseline; AFTER_TARGET means the task "
                  "is allocated to a program milestone later than the demo's target):", "",
                  "| Repository | Repository milestone | Program milestone | Allocation | Tasks | Weight | Credited weight |",
                  "|---|---|---|---|---|---|---|"]
            L += [f"| {g['workstream']} | {g['repo_milestone']} | {g['program_milestone'] or 'n/a'} | {g['allocation']} | "
                  f"{', '.join(g['tasks'])} | {g['weight']} | {g['credited_weight']} |" for g in r["matrix"]]
        if r["tasks"] or r["planning_tasks"]:
            L += ["", "| Task | Title | Repository | Repository milestone | Allocation | Weight | Credit | Currency (commit-gap) |",
                  "|---|---|---|---|---|---|---|---|"]
            L += [f"| {t['id']} | {str(t['title'] or '').replace('|', '/')} | {t['workstream']} | {t['repo_milestone']} | "
                  f"{t['allocation']} | {t['weight']} | {'yes' if t['credit'] else 'no'} | {t['currency'] or 'n/a'} |" for t in r["tasks"]]
            L += [f"| {t} | planning task | n/a | n/a | n/a | not counted | no | n/a |" for t in r["planning_tasks"]]
    other = [p for p in dr["problems"] if not any(p in r["problems"] for r in dr["demos"])]
    if other:
        L += ["", "### Register problems", ""] + [f"- {p}" for p in other]
    return L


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


def plan_ids(root):
    """IDs of the planning tasks in the plan register (valid but not baselined)."""
    try:
        import plan_register
        rows, _text, _errs = plan_register.load(Path(root))
    except Exception:  # missing or unreadable plan data: no planning IDs are known
        return frozenset()
    return frozenset(r["id"] for r in (rows or []) if r.get("record_type") == "PLANNING_TASK")


def check(root, plan_task_ids=None):
    """Validate the committed register against the committed baseline and decisions. Returns problems."""
    if plan_task_ids is None:
        plan_task_ids = plan_ids(root)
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
