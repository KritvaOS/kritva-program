# Program Status

**Owner of:** detailed current status — accepted progress, schedule variance, blockers, dependencies, decisions needed, next actions, evidence.
**As of:** 2026-12-29 · **Status:** CURRENT (owner-maintained phase status; figures are a snapshot of STATUS_VIEW.md)

## Summary

| Item | Value |
|---|---|
| Current phase | P2 BUILD & ARTIFACT (P0 closed, D-118; P1 closed 2026-12-07 through its approved completion record; later milestones started under recorded waivers; P6 on HOLD; D-248) |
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

## Demos

Demo status is generated and not copied here (D-177). See the Demos section of STATUS_VIEW.md and the demo register in STATUS_DETAIL.md; the register itself is `v2/tracking/demo_register.json`. The dependency progress shown there counts accepted baselined tasks only: it is not demo readiness and not milestone completion, and it never changes the V2 program percentage. The Demos section shows target and upstream milestone context beside each figure, and the detail report holds the demo dependency matrix by repository, repository milestone and task.

Demo list (D-199). Mapping says whether the owner has approved a task mapping. Readiness and execution are owner-declared. Progress figures are generated in STATUS_VIEW.md and are not copied here.

| ID | Demo | Kind | Target milestone | Approved mapping | Readiness | Execution |
|---|---|---|---|---|---|---|
| SW-DEMO-01 | Studio | Software | Not confirmed | No | NOT_ASSESSED | NOT_STARTED |
| SW-DEMO-02 | SDK / Build | Software | V2-M2 | Yes (D-181) | NOT_ASSESSED | NOT_STARTED |
| SW-DEMO-03 | Control Plane | Software | Not confirmed | No | NOT_ASSESSED | NOT_STARTED |
| SW-DEMO-04 | Developer Experience | Software | V2-M4 | No | NOT_ASSESSED | NOT_STARTED |
| SW-DEMO-05 | Robotics Runtime | Software | V2-M5 | Yes (D-203, v2) | NOT_ASSESSED | NOT_STARTED |
| SW-DEMO-06 | Mind / Skill | Software | Not confirmed | No | NOT_ASSESSED | NOT_STARTED |
| SW-DEMO-07 | Simulation | Software | Not confirmed | No | NOT_ASSESSED | NOT_STARTED |
| SW-DEMO-08 | Integrated Platform | Software | Not confirmed | No | NOT_ASSESSED | NOT_STARTED |
| HW-DEMO-01 | MCU Subnode | Hardware | V2-M6 (proposed association) | No | HOLD | NOT_STARTED |
| HW-DEMO-02 | Motor Endpoint | Hardware | V2-M6 (proposed association) | No | HOLD | NOT_STARTED |
| HW-DEMO-03 | FOC Control | Hardware | V2-M6 (proposed association) | No | HOLD | NOT_STARTED |
| HW-DEMO-04 | Communication | Hardware | V2-M6 (proposed association) | No | HOLD | NOT_STARTED |
| HW-DEMO-05 | Actuator Integration | Hardware | V2-M6 (proposed association) | No | HOLD | NOT_STARTED |
| HW-DEMO-06 | Robot Integration | Hardware | V2-M6 (proposed association) | No | HOLD | NOT_STARTED |

Plan of record (owner decisions; no figures here):

- First demo: SDK / Build, for open-source contributors and internal validation. A labelled development preview is acceptable, and the formal date is conditional on milestone closure (D-184). Robotics Runtime follows. Mappings: D-181 and D-180.
- The other twelve demos are listed as NOT_MAPPED (D-199). A demo is mapped when the owner approves a mapping bound to a hash (D-177). Planning-register tasks may be listed in a mapping but never count toward progress and block READY. NOT_MAPPED is not 0%.
- Hardware demos are held. They stay NOT_MAPPED and on HOLD until PD-002 and the V2-M6 reopening criteria are decided; V2-M6 is a proposed association only. Mechanical work is paper-only under D-003 (D-192 to D-194), and CAD needs a separate scope-specific owner decision (D-193).

## Completed since the last update (2026-10-09)

- V2-M0 closed through a completion record (D-118); closure is not credit.
- Baseline advanced to v18 (approved); every counted task has a non-zero weight.
- Status is generated from committed data; accepted engineering progress is reported in STATUS_VIEW.md after the CI_DEV_INFRA and MIND reports were refreshed on 2026-11-28.
- Demo tracking is in the status pipeline: KRP-ENG-002 is accepted (D-178), the demo register has two owner-approved pilot mappings (D-180, D-181), and the first demo audience, preview status and conditional date are recorded (D-184).
- The V2-M4 identity and its place in the program are recorded (D-186, D-189).

## Blockers / open items

1. PD-002: reopening criteria for P6 LAB & ROBOT are not defined (owner: Dinesh).
2. 18 workstreams have no status source (UNVERIFIED); they earn no credit and are mostly out of this view's scope.
3. Status reports do not expire on age (commit-gap rule, D-164/D-165). A task loses credit only when its scope or shared material changed after the report's source commit.
4. V2-M1 is the milestone to watch. Its exit conditions need the Skill contract reviewed and tagged v0.1.0 as defined in D-195, the Motion preview tag (D-190) and an approved completion record (D-182). Schedule health is generated in STATUS_VIEW.md.
5. Hardware demos are listed but held: they cannot be mapped or planned until PD-002 and the V2-M6 reopening criteria are decided (D-177, D-199); CAD stays gated (D-193).

## Decisions needed

- PD-002: P6 LAB & ROBOT reopening criteria.
- PD-020: Control Plane capability ownership and repository location (not blocking; revisit during V2-M3 planning).

## Next actions

| # | Action | Dependency | Expected outcome |
|---|---|---|---|
| 1 | Refresh a report when its task's files change; there is no calendar deadline | None | No tasks reported against an outdated source commit |
| 2 | Decide PD-002 | Owner decision | P6 reopening rules recorded |
| 3 | Decide how to treat the 18 workstreams with no status source | Owner decision | Warnings fall or sources are registered |
| 4 | Refresh the CI_DEV_INFRA report after this change lands, so KRP-ENG-002 keeps its credit | Report refresh (D-165) | KRP-ENG-002 current under the commit-gap rule |
| 5 | Map the listed software demos one at a time; planning tasks may be listed but earn no credit | Owner approval of each mapping (D-177) | NOT_MAPPED demos gain approved mappings through the decision process |
