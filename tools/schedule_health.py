#!/usr/bin/env python3
"""Schedule health, execution state and period change for the executive view (display only).

Never feeds credit, the baseline, approvals, gates or milestone closure. Everything here is derived from the
already-validated consolidated data; the Markdown templates do no calculation of their own.

Three independent dimensions per milestone (owner-approved direction, 2026-11-30):

* Execution state: NOT_STARTED / IN_PROGRESS / CLOSED (HOLD for a milestone with no approved target date).
* Schedule health: GREEN / AMBER / RED / HOLD / UNKNOWN.
* Sequence compliance: OK / WAIVED / VIOLATION (tools/sequence_check.py). A waiver does not by itself make a milestone AMBER.

Schedule health rules (owner approved the draft in chat on 2026-11-30):

* HOLD    the milestone has no approved target date (explicit owner hold).
* GREEN   closed, or none of the conditions below fired.
* AMBER   fewer than AMBER_DAYS days to the target and a completion share below AMBER_PCT, or a recorded blocking decision
          names the milestone.
* RED     the target date has passed and the milestone is still open.
* UNKNOWN a rule input is missing (no snapshot date, bad target date, no weight to measure completion). Never GREEN.

Not evaluated, because the owner has not defined them yet: critical gate failure (RED) and critical unresolved dependency
(AMBER). GREEN therefore means "no evaluated condition fired", not "no risk". The view says so next to the table.

Aggregation (proposed, not yet owner approved): overall schedule health is the worst health among milestones that are open
and not on HOLD; UNKNOWN ranks above GREEN so a missing input can never produce an overall GREEN.

Period change: dashboard values are compared with the previous committed consolidated_status.json, exactly like the
"What changed" record, so regeneration is idempotent and `--check` stays deterministic.
"""
import datetime as dt
import re

AMBER_DAYS = 45
AMBER_PCT = 75.0
RANK = {"GREEN": 0, "UNKNOWN": 1, "AMBER": 2, "RED": 3}
DONE_STATES = {"COMPLETE", "COMPLETED", "ACCEPTED"}


def _date(s):
    try:
        return dt.date.fromisoformat(str(s)[:10])
    except (TypeError, ValueError):
        return None


def days_left(target, as_of):
    """Whole calendar days from as_of to target (negative when passed). None when either date is missing or invalid."""
    t, a = _date(target), _date(as_of)
    return None if t is None or a is None else (t - a).days


def share(done, total):
    return None if not total else done / total * 100.0


def _sequence(c):
    return {r["milestone"]: r for r in (c.get("sequence") or [])}


def blocking_decisions(c):
    """{milestone id like 'M6': [record ids]} from the pending, blocking decisions of the V2 plan data."""
    out = {}
    pdata = c.get("v2_plan_data")
    if not pdata:
        return out
    import planning as _pl
    for x in _pl.pending_decisions(pdata):
        if x.get("blocking"):
            for b in x.get("blocks") or []:
                out.setdefault(str(b).replace("V2-", ""), []).append(x["record_id"])
    return out


def open_tasks(c, k):
    """Statuses of the milestone's tasks that are not yet credited or complete: plan rows and baseline tasks."""
    out = []
    reg = c.get("plan_register") or {}
    for t in reg.get("tasks", []):
        if t["milestone"] == k and t["status"].split(" ")[0] not in DONE_STATES:
            out.append((t["id"], t["status"].split(" ")[0]))
    for t in c.get("tasks", []):
        if str(t.get("milestone_id") or "").startswith(f"V2-{k}-") and not t.get("credit"):
            out.append((t["task_id"], (t.get("execution") or "NOT_REPORTED")))
    return sorted(out)


def milestone_health(m, as_of, blocking):
    """m: {closed, hold, target_date, accepted, total}. Returns (health, [reasons])."""
    if m["hold"]:
        return "HOLD", ["no approved target date (owner hold)"] + ([f"blocking decision {', '.join(blocking)}"] if blocking else [])
    if m["closed"]:
        return "GREEN", ["closed"]
    d = days_left(m["target_date"], as_of)
    if d is None:
        return "UNKNOWN", ["target date or snapshot date missing or invalid"]
    if d < 0:
        return "RED", [f"target {m['target_date']} passed {-d} day(s) ago and the milestone is open"]
    reasons = []
    pct = share(m["accepted"], m["total"])
    if d < AMBER_DAYS:
        if pct is None:
            return "UNKNOWN", [f"{d} day(s) to target but no weight to measure completion"]
        if pct < AMBER_PCT:
            reasons.append(f"{d} day(s) to target, {pct:.1f}% complete (under {AMBER_PCT:.0f}%)")
    if blocking:
        reasons.append(f"blocking decision {', '.join(blocking)}")
    return ("AMBER" if reasons else "GREEN"), reasons


def compute(c):
    """The schedule block of the consolidated data, or None when the plan data needed for it is missing."""
    vp, reg = c.get("v2_plan"), c.get("plan_register")
    as_of = (c.get("generated_at") or "")[:10]
    if not vp or not reg:
        return None
    meta = {m["id"].replace("V2-", ""): m for m in vp["milestones"]}
    seq, blk = _sequence(c), blocking_decisions(c)
    titles = reg.get("titles") or {}
    rows = []
    for i in range(9):
        k = f"M{i}"
        m = meta.get(k)
        if not m:
            continue
        v = reg["by_milestone"].get(k, {"baseline": 0, "accepted": 0, "point": 0, "rows": 0})
        mm = {"closed": bool(m.get("closed")), "hold": not m.get("target_date"), "target_date": m.get("target_date"),
              "accepted": v["accepted"], "total": v["baseline"] + v["point"]}
        health, reasons = milestone_health(mm, as_of, blk.get(k, []))
        sq = seq.get(k)
        if mm["hold"]:
            execution = "HOLD"
        elif mm["closed"]:
            execution = "CLOSED"
        elif (sq and sq["started"]) or mm["accepted"] > 0:
            execution = "IN_PROGRESS"
        else:
            execution = "NOT_STARTED"
        rows.append({"milestone": k, "title": titles.get(k) or (m.get("phase") or "").split(" ", 1)[-1], "target_date": m.get("target_date"),
                     "days_left": None if mm["hold"] else days_left(m.get("target_date"), as_of), "execution": execution,
                     "sequence": sq["status"] if sq else "n/a", "waiver": sq["waiver"] if sq else [],
                     "open_predecessors": sq["open_predecessors"] if sq else [],
                     "accepted": mm["accepted"], "total": mm["total"], "share": share(mm["accepted"], mm["total"]),
                     "health": health, "reasons": reasons, "blocking_decisions": blk.get(k, [])})
    live = [r for r in rows if r["execution"] not in ("CLOSED", "HOLD")]
    worst = max((r["health"] for r in live), key=lambda h: RANK.get(h, 1), default="UNKNOWN")
    drivers = [r for r in live if r["health"] == worst and worst != "GREEN"]
    upcoming = sorted((r for r in live if r["target_date"]), key=lambda r: r["target_date"])
    return {"as_of": as_of or None, "rule": {"amber_days": AMBER_DAYS, "amber_pct": AMBER_PCT}, "milestones": rows,
            "overall": {"health": worst if live else "UNKNOWN",
                        "reason": "; ".join(f"{r['milestone']}: {'; '.join(r['reasons'])}" for r in drivers[:3])
                        or ("no evaluated condition fired" if live else "no open milestone to evaluate")},
            "next": upcoming[0]["milestone"] if upcoming else None}


def consolidated_facts(totals):
    """The figures the period change compares. totals: dashboard.totals(c) (None when the plan register is missing)."""
    if not totals:
        return None
    return {"accepted": totals["acc"], "total": totals["tot"], "tasks_accepted": totals["tacc"], "tasks_total": totals["ttot"]}


def period_record(prev, facts, generated_at):
    """prev: the previous consolidated_status.json (or None). Idempotent: unchanged figures carry the earlier record over."""
    empty = {"since": None, "recorded_at": generated_at, "from": None, "to": facts}
    if facts is None:
        return None
    pf = (prev or {}).get("consolidated_facts")
    if not pf:
        return empty
    if pf == facts:
        return (prev.get("period") or empty)
    return {"since": prev.get("generated_at"), "recorded_at": generated_at, "from": pf, "to": facts}


def period_text(p):
    """One plain sentence, or None when no earlier figures are recorded."""
    if not p or not p.get("since") or not p.get("from"):
        return None
    a, b = p["from"], p["to"]
    sa, sb = share(a["accepted"], a["total"]), share(b["accepted"], b["total"])
    pts = None if sa is None or sb is None else round(sb, 1) - round(sa, 1)
    out = (f"Accepted weight {b['accepted'] - a['accepted']:+d} ({a['accepted']} to {b['accepted']}), "
           f"total scope {b['total'] - a['total']:+d} ({a['total']} to {b['total']})")
    if pts is not None:
        out += f", share {pts:+.1f} points ({sa:.1f}% to {sb:.1f}%)"
    out += f"; tasks accepted {b['tasks_accepted'] - a['tasks_accepted']:+d} ({a['tasks_accepted']} to {b['tasks_accepted']})"
    if (b["total"] - a["total"]) > 0 and (b["accepted"] - a["accepted"]) >= 0 and pts is not None and pts < 0:
        out += ". The share fell because total scope grew faster than accepted weight, not because accepted work was lost"
    return out + f". Compared with the snapshot generated {p['since']}."


def short(s):
    return re.sub(r"\s+", " ", str(s)).strip()
