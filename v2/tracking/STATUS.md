# Program Status

**Owner of:** detailed current status — accepted progress, schedule variance, blockers, dependencies, decisions needed, next actions, evidence.
**As of:** 2026-11-28 · **Status:** CURRENT (owner-maintained phase status; figures are a snapshot of STATUS_VIEW.md)

## Summary

| Item | Value |
|---|---|
| Current phase | P1 STUDIO (P0 closed, D-118; later milestones started under recorded waivers; P6 on HOLD) |
| Repository state | Baseline v18 approved; status views are generated into STATUS_VIEW.md and STATUS_DETAIL.md |
| Accepted progress | see STATUS_VIEW.md (figures are generated there and deliberately not copied here, so they cannot drift) |
| Schedule | Owner-approved planning dates per milestone (reforecast D-160, horizon 2027-10-14); not commitments |
| Mechanical | HOLD |

## Phase progress

| Phase | Name | Execution | Review | Acceptance | Accepted progress |
|---|---|---|---|---|---|
| P0 | FOUNDATION | COMPLETE | RECORDED | CLOSED (D-118) | see STATUS_VIEW.md (closure is not credit) |
| P1 | STUDIO | IN_PROGRESS | — | — | see STATUS_VIEW.md |
| P2–P8 | — | IN_PROGRESS | — | — | see STATUS_VIEW.md |

V2-M4 has no accepted weight yet and V2-M6 is on HOLD (excluded). Milestone-level figures live in STATUS_VIEW.md so they are not copied here and cannot drift.

## Completed since the last update (2026-10-09)

- V2-M0 closed through a completion record (D-118); closure is not credit.
- Baseline advanced to v18 (approved); every counted task has a non-zero weight.
- Status is generated from committed data; accepted engineering progress is reported in STATUS_VIEW.md after the CI_DEV_INFRA and MIND reports were refreshed on 2026-11-28.

## Blockers / open items

1. PD-002: reopening criteria for P6 LAB & ROBOT are not defined (owner: Dinesh).
2. 18 workstreams have no status source (UNVERIFIED); they earn no credit and are mostly out of this view's scope.
3. Status reports do not expire on age (commit-gap rule, D-164/D-165). A task loses credit only when its scope or shared material changed after the report's source commit.

## Decisions needed

- PD-002: P6 LAB & ROBOT reopening criteria.

## Next actions

| # | Action | Dependency | Expected outcome |
|---|---|---|---|
| 1 | Refresh a report when its task's files change; there is no calendar deadline | None | No tasks reported against an outdated source commit |
| 2 | Decide PD-002 | Owner decision | P6 reopening rules recorded |
| 3 | Decide how to treat the 18 workstreams with no status source | Owner decision | Warnings fall or sources are registered |
