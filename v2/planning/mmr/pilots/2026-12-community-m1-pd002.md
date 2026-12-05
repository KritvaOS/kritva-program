# Community MMR governance/readiness pilot — V2-M1 STUDIO and PD-002

**Status:** PROVISIONAL PILOT — not an adopted MMR review record  
**Programme:** `kritva-program`  
**Authority:** `PUB:D-196`; pilot authorization `PUB:D-198`  
**Review window:** Week commencing 2026-12-07  
**Scope:** `kritva-program::V2-M1` STUDIO closure and PD-002 only  
**Prepared:** 2026-12-05  
**MMR-OI-008:** OPEN — this pilot does not close it

## Purpose and boundary

Conduct a narrow event-triggered governance/readiness review before the V2-M1 target date. This file is a provisional pilot planning and evidence record. It is not a conforming/adopted MMR review record, does not establish operational MMR adoption, and must not be treated as approval, acceptance, gate closure, milestone closure or credit.

The pilot is authorized under the Community event-triggered review policy in PUB:D-196. The Owner remains the approval authority under the existing programme process. Owner-held review is not independent review; D-047 limitations continue to apply.

## Review questions

1. What evidence is available for each V2-M1 STUDIO exit condition, and what remains incomplete or unverified?
2. What is the current state of the serial dependency chain `PROPOSED-NEW-COMMUNITY-002 -> 018-01 -> 018-02`, based on the authoritative pinned records?
3. What decision is required for PD-002 (P6 LAB & ROBOT reopening criteria), who owns that decision, and what evidence is needed?
4. Which matters require prompt Owner escalation under PUB:D-196?

## Source cutoff and pinned inputs

The pilot baseline snapshot is Community `main` commit `f6abbbce0e9002ca2ec838bafc351ca061c1ba90` (40-character commit SHA). The following files are to be read at exactly that commit; branch names or later revisions must not silently replace these pins.

| Source | Repository-relative path | Commit | Use |
|---|---|---|---|
| Community status summary | `v2/tracking/STATUS_VIEW.md` | `f6abbbce0e9002ca2ec838bafc351ca061c1ba90` | Snapshot context for milestone/status claims |
| Owner-maintained programme status | `v2/tracking/STATUS.md` | `f6abbbce0e9002ca2ec838bafc351ca061c1ba90` | Blockers, next actions and PD-002 context |
| Milestone definitions | `v2/planning/milestones.json` | `f6abbbce0e9002ca2ec838bafc351ca061c1ba90` | Canonical V2-M1 scope and target |
| Programme decisions | `v2/DECISIONS.md` | `f6abbbce0e9002ca2ec838bafc351ca061c1ba90` | Decision authority and PD-002 context |
| Approved baseline | `v2/tracking/baseline.json` | `f6abbbce0e9002ca2ec838bafc351ca061c1ba90` | Read-only reference; no edits or credit changes |

The owner-reported 2026-12-05 09:09Z STATUS_VIEW observation (V2-M1 AMBER, 47.5% / 19 of 40, 26 days to 2026-12-31, serial chain not started) is a trigger supplied for this pilot. It must be verified against the pinned files before being treated as a finding. If that snapshot is not present at the pinned commit, record the discrepancy and pin the actual originating commit as an additional source; do not backdate or silently substitute evidence.

## Conduct and reporting

The reviewer records, after the review occurs:
- review date/time and participants;
- each V2-M1 exit condition as evidenced, incomplete or unverified, with source path and full commit SHA;
- the serial dependency chain state and blockers;
- PD-002 decision question, decision authority and escalation requested;
- material contradictions, missing evidence and limitations;
- any requested follow-up, clearly distinguishing MMR-owned actions from references to source-owned actions.

No findings, decisions, action owners, due dates, closure status or outcomes are pre-populated by this planning note. Do not infer a PASS or milestone closure from commits, merges, CI success, generated status or AI analysis.

## Explicit exclusions

- No change to baseline, approvals, gate closures, milestone definitions, credit, engineering task acceptance or safety/security authorization.
- No closure of V2-M1 or PD-002 by this pilot.
- No creation of a shared or cross-programme action register.
- No claim that MMR-OI-008 is resolved or that MMR is operationally adopted.
- Enterprise remains outside this Community pilot and retains its independent authority and records.

## Completion

After the event-triggered review is actually conducted, append a dated pilot outcome section or create a new superseding pilot outcome file. Preserve this authorization and the source cutoff above unchanged. Any resulting programme decision must be separately recorded in the Community append-only decision log.
