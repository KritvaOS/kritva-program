---
document: SEVEN_REPO_PLAN_REGISTER
status: DRAFT
classification: PLANNING_ONLY
credit_eligible: false
owner: Dinesh
date: 2026-11-07
scope:
  repositories:
    - kritva-program
    - kritva-core
    - kritvaos-community
    - kritva-sense
    - kritva-mind
    - kritva-motion
    - kritva-skill
    - kritva-sdk
---

# Seven-repository plan register (DRAFT, planning only)

Owner instruction (Dinesh, chat, 2026-11-07): the proposed plan is treated as owner-approved (`APPROVED_PLAN`), and every planning row has a non-zero weight. Plan approval is not task acceptance: no row earns credit, no baseline version changes, and nothing here edits `baselines/`, `planning_inventory.json` or any generated status file. Credit still needs an approved baseline task, an approval PASS, task COMPLETE and CI evidence on the approved commit.

Interim review: approvals are owner-held under D-047 and are not independent. Weights are planning anchors, not effort. Ranges are point +-1 unless widened (KOS-MIND-005, KOS-MIND-007 and PROPOSED-NEW-SKILL-003 are wider).

Out of scope, aligned separately: kritva-enterprise_program, kritva-raas, all mechanical and actuator work (V2-M6 on HOLD).

Source commits when this was prepared (local main, equal to GitHub main): kritva-program 4a35519870b44e83c5cffb4e53e630f11434ec51; kritva-core 9fe6aa65303cae1bfe8a9d428f0dc0b32e649073; kritvaos-community a4d4fbfaaddb684bae971f2081f5ca5f678d9be5; kritva-sense ddf95185341656bea5f26b2f9196838321853852; kritva-motion cc4503f0b43a3c4e43ed69daf8b557806c28d377; kritva-mind 8cc33291919ce5599d60351d0cf181ea19cdf0ff; kritva-skill c17192001f6c672819589857e8644ad21573d8d8.

D-151 re-homed six D-109 SDK rows from Community to the SDK repository (IDs and weights unchanged) and D-153 added eight SDK planning rows (40 weight) and authorized this register change; the register therefore covered eight repositories (kritva-sdk added). D-170 re-homes the two D-109 Studio rows to the Studio repository (IDs and weights unchanged) and adds three Studio planning rows (14 weight), so the register now covers nine repositories (kritva-studio added). The seven-repository title is historical.

## 1. Reconciliation totals

| Subset | Rows | Point | Low | High |
|---|---:|---:|---:|---:|
| Original planning rows | 18 | 98 | 77 | 120 |
| Approved child rows | 23 | 108 | 85 | 131 |
| New SDK planning rows (D-153) | 5 | 25 | 18 | 33 |
| New Studio planning rows (D-170) | 2 | 10 | 8 | 14 |
| New Community planning row (D-201) | 1 | 5 | 4 | 6 |
| New Core and Mind planning rows (D-232, D-234) | 2 | 10 | 7 | 13 |
| Counted planning register | 51 | 256 | 199 | 317 |
| Retired parents (not counted) | 14 | - | - | - |
| Moved to the baseline in v11 (D-117, not counted) | 10 | 34 | 24 | 44 |
| Of those, descoped and removed from baseline v12 (D-119, not counted) | 1 | 2 | 1 | 3 |
| Moved to the baseline in v13 (D-125, not counted) | 1 | 5 | 4 | 6 |
| Moved to the baseline in v16 (D-155, not counted) | 4 | 18 | 14 | 23 |
| Moved to the baseline in v17 (D-161, not counted) | 1 | 5 | 4 | 6 |
| Moved to the baseline in v19 (D-220, not counted) | 5 | 21 | 16 | 26 |
| Retired in v20 (D-222, replaced by KOS-SIM-003, not counted) | 1 | 5 | 4 | 6 |

V2 baseline (v11, once frozen) is separate: 101 V2 weight, 54 accepted, 23 task rows, because the ten M0 rows above moved from this register into the baseline (D-117). Total plan weight 101 + 241 = 342 [280-405], unchanged by the move; baseline v12 (D-119) then removes the descoped Community task (weight 2), so the V2 baseline is 99 and the total 99 + 241 = 340; provisional accepted share 54/342 = 15.8% [13.3-19.3%]. These measures are never blended with the historical 155/171 (90.64%, PRE_V2 plus V2).

## 2. Roll-up by milestone (planning rows only)

| Milestone | Rows | Point | Low | High | V2 baseline | Accepted |
|---|---:|---:|---:|---:|---:|---:|
| M0 | 0 | 0 | 0 | 0 | 32 | 0 |
| M1 | 0 | 0 | 0 | 0 | 40 | 10 |
| M2 | 11 | 50 | 39 | 62 | 64 | 19 |
| M3 | 14 | 72 | 54 | 93 | 5 | 0 |
| M4 | 4 | 18 | 14 | 22 | 0 | 0 |
| M5 | 11 | 58 | 45 | 71 | 5 | 5 |
| M7 | 4 | 17 | 13 | 21 | 9 | 9 |
| M8 | 7 | 41 | 34 | 48 | 11 | 11 |
| Total | 51 | 256 | 199 | 317 | 166 | 54 |

M6 is excluded (HOLD). M4 reuses the ID as Developer Experience and Ecosystem.

Milestone titles used by this plan (status views show these titles). Booking and commercial work belongs to kritva-raas, which is outside this plan, so M4 carries the Developer Experience and Ecosystem scope here. The M4 target date is carried over from the V2-M4 record and must be re-confirmed for the new scope. The text in brackets after M1's title only says what its progress measures (the M1 tasks are capability contracts, architecture and Studio scope documents, not Studio code); the milestone's name is still STUDIO.

| Milestone | Plan title |
|---|---|
| M0 | FOUNDATION |
| M1 | STUDIO (Studio scope and capability contracts; no Studio code) |
| M2 | BUILD & ARTIFACT |
| M3 | CONTROL PLANE |
| M4 | DEVELOPER EXPERIENCE & ECOSYSTEM |
| M5 | EXECUTION |
| M6 | LAB & ROBOT (HOLD, excluded) |
| M7 | LIVE & RESULTS |
| M8 | PRODUCTION |

## 3. Roll-up by repository (planning rows only)

| Repository | Rows | Point | Low | High |
|---|---:|---:|---:|---:|
| Program | 1 | 5 | 4 | 6 |
| Core | 3 | 19 | 15 | 23 |
| Community | 19 | 90 | 71 | 109 |
| Sense | 0 | 0 | 0 | 0 |
| Mind | 9 | 47 | 36 | 58 |
| Motion | 2 | 12 | 10 | 14 |
| Skill | 4 | 21 | 16 | 27 |
| SDK | 9 | 43 | 32 | 55 |
| Studio | 4 | 19 | 15 | 25 |
| Total | 51 | 256 | 199 | 317 |

## 4. Column definitions

`record_type` PLANNING_TASK or RETIRED_PARENT; `id` full stable ID; `repo`; `milestone` V2 milestone; `title`; `parent_id` for child rows; `weight_point`, `low`, `high` approved planning estimate (blank for retired parents); `plan_state` APPROVED_PLAN or DECOMPOSED_REPLACED; `execution_status` as last reported, never inferred from plan approval; `credit` always 0; `counted` true for the 49 planning rows; `dependencies`.

Titles and execution statuses are register-friendly summaries. Before relying on one that mirrors an existing repository task (KOS-MIND-001, 002, 004 to 008; KOS-SKILL-001), check that repository's own task file.

## 5. Original planning rows (18)

| record_type | id | repo | milestone | title | parent_id | weight_point | low | high | plan_state | execution_status | credit | counted | dependencies |
|---|---|---|---|---|---|---:|---:|---:|---|---|---:|---|---|
| PLANNING_TASK | PROPOSED-NEW-PROGRAM-002 | Program | M8 | Production governance and release readiness |  | 5 | 4 | 6 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: none |
| PLANNING_TASK | PROPOSED-NEW-CORE-002 | Core | M2 | Core build and artifact integration |  | 5 | 4 | 6 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: none |
| PLANNING_TASK | PROPOSED-NEW-CORE-003 | Core | M8 | Core release and security review |  | 6 | 5 | 7 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-CORE-002 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-006 | Community | M3 | Control Plane service conformance |  | 5 | 4 | 6 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-005-02 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-015 | Community | M7 | Live and results public documentation |  | 3 | 2 | 4 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-014-02 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-017 | Community | M8 | Community release and security review |  | 6 | 5 | 7 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-016-02 |
| PLANNING_TASK | KOS-MIND-002 | Mind | M2 | Mind validation and semantics implementation |  | 5 | 4 | 6 | APPROVED_PLAN | IN_PROGRESS | 0 | true | PROPOSED: KOS-MIND-001 |
| PLANNING_TASK | KOS-MIND-004 | Mind | M2 | Mind capability and contract integration |  | 6 | 5 | 7 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-MIND-003-02 |
| PLANNING_TASK | KOS-MIND-005 | Mind | M5 | Mind execution and runtime integration |  | 6 | 4 | 8 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: KOS-MIND-004 |
| PLANNING_TASK | KOS-MIND-006 | Mind | M5 | Mind execution conformance and validation |  | 6 | 5 | 7 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: KOS-MIND-005 |
| PLANNING_TASK | KOS-MIND-007 | Mind | M5 | Joint Mind-to-Skill integration |  | 6 | 4 | 8 | APPROVED_PLAN | NOT_STARTED | 0 | true | KOS-SKILL-001 |
| PLANNING_TASK | KOS-MIND-008 | Mind | M8 | Mind production readiness and release review |  | 6 | 5 | 7 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: KOS-MIND-007 |
| PLANNING_TASK | PROPOSED-NEW-MOTION-002 | Motion | M5 | Motion simulated execution integration |  | 6 | 5 | 7 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: none |
| PLANNING_TASK | PROPOSED-NEW-MOTION-003 | Motion | M8 | Motion production and security review |  | 6 | 5 | 7 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-MOTION-002 |
| PLANNING_TASK | PROPOSED-NEW-SKILL-002 | Skill | M2 | Skill build and package integration |  | 4 | 3 | 5 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: KOS-SKILL-001 |
| PLANNING_TASK | PROPOSED-NEW-SKILL-003 | Skill | M3 | Skill Control Plane registration and consumption |  | 5 | 3 | 8 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-SKILL-002 |
| PLANNING_TASK | PROPOSED-NEW-SKILL-004 | Skill | M5 | Skill runtime execution against simulated capabilities |  | 6 | 5 | 7 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-SKILL-003 |
| PLANNING_TASK | PROPOSED-NEW-SKILL-005 | Skill | M8 | Skill production readiness and release review |  | 6 | 5 | 7 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-SKILL-004 |

## 6. Child rows (23)

| record_type | id | repo | milestone | title | parent_id | weight_point | low | high | plan_state | execution_status | credit | counted | dependencies |
|---|---|---|---|---|---|---:|---:|---:|---|---|---:|---|---|
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-003-01 | Community | M2 | Build artifact handoff specification and metadata | PROPOSED-NEW-COMMUNITY-003 | 4 | 3 | 5 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-018-02 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-003-02 | Community | M2 | Reproducible integration build and artifact hash | PROPOSED-NEW-COMMUNITY-003 | 5 | 4 | 6 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-003-01 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-004-02 | Community | M2 | Deterministic simulator artifact handoff tests | PROPOSED-NEW-COMMUNITY-004 | 4 | 3 | 5 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: KOS-SIM-003 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-007-01 | Community | M3 | Control Plane API resource model and versioning | PROPOSED-NEW-COMMUNITY-007 | 5 | 4 | 6 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-006 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-007-02 | Community | M3 | API schema validation and compatibility fixtures | PROPOSED-NEW-COMMUNITY-007 | 4 | 3 | 5 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-007-01 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-008-01 | Community | M3 | Job and run lifecycle model | PROPOSED-NEW-COMMUNITY-008 | 5 | 4 | 6 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-007-02 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-008-02 | Community | M3 | Deterministic lifecycle transition tests | PROPOSED-NEW-COMMUNITY-008 | 5 | 4 | 6 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-008-01 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-009-01 | Community | M3 | Authorization principals, permissions and resource scope | PROPOSED-NEW-COMMUNITY-009 | 4 | 3 | 5 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-008-02 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-009-02 | Community | M3 | Authorization allow/deny conformance tests | PROPOSED-NEW-COMMUNITY-009 | 5 | 4 | 6 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-009-01 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-010-01 | Community | M3 | Control Plane service conformance harness and traceability | PROPOSED-NEW-COMMUNITY-010 | 5 | 4 | 6 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-009-02 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-010-02 | Community | M3 | API, lifecycle and authorization integration tests | PROPOSED-NEW-COMMUNITY-010 | 5 | 4 | 6 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-010-01 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-011-01 | Studio | M4 | Studio workflow model | PROPOSED-NEW-COMMUNITY-011 | 5 | 4 | 6 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-010-02 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-011-02 | Studio | M4 | Demonstrable Studio sample-project workflow | PROPOSED-NEW-COMMUNITY-011 | 4 | 3 | 5 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-011-01 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-012-01 | SDK | M4 | SDK Python developer API (CLI is owned by Studio, D-201) | PROPOSED-NEW-COMMUNITY-012 | 4 | 3 | 5 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-011-02 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-012-02 | SDK | M4 | SDK examples, documentation and clean-environment tests | PROPOSED-NEW-COMMUNITY-012 | 5 | 4 | 6 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-012-01 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-013-01 | Community | M5 | Simulator job execution orchestration | PROPOSED-NEW-COMMUNITY-013 | 5 | 4 | 6 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-012-02 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-013-02 | Community | M5 | Deterministic execution and result handoff | PROPOSED-NEW-COMMUNITY-013 | 5 | 4 | 6 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-013-01 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-014-01 | SDK | M5 | SDK job submit, status and cancel integration | PROPOSED-NEW-COMMUNITY-014 | 4 | 3 | 5 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-013-02 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-014-02 | SDK | M5 | SDK result retrieval and error handling | PROPOSED-NEW-COMMUNITY-014 | 5 | 4 | 6 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-014-01 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-016-01 | Community | M7 | Telemetry and results ingestion using Sense stream contract | PROPOSED-NEW-COMMUNITY-016 | 5 | 4 | 6 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-015 |
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-016-02 | Community | M7 | Correlation, query and export end-to-end traceability | PROPOSED-NEW-COMMUNITY-016 | 5 | 4 | 6 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-COMMUNITY-016-01 |
| PLANNING_TASK | PROPOSED-NEW-MIND-003-01 | Mind | M2 | Context lifecycle model | KOS-MIND-003 | 5 | 4 | 6 | APPROVED_PLAN | NOT_STARTED | 0 | true | KOS-MIND-001 accepted |
| PLANNING_TASK | PROPOSED-NEW-MIND-003-02 | Mind | M2 | Edge and Hybrid context conformance fixtures | KOS-MIND-003 | 5 | 4 | 6 | APPROVED_PLAN | NOT_STARTED | 0 | true | KOS-MIND-001 accepted |

## 7. Retired parents (14, DECOMPOSED_REPLACED, no weight, not counted)

| record_type | id | repo | milestone | title | parent_id | weight_point | low | high | plan_state | execution_status | credit | counted | dependencies |
|---|---|---|---|---|---|---:|---:|---:|---|---|---:|---|---|
| RETIRED_PARENT | PROPOSED-NEW-COMMUNITY-003 | Community | M2 | Build artifact handoff and integration |  |  |  |  | DECOMPOSED_REPLACED | NOT_COUNTED | 0 | false |  |
| RETIRED_PARENT | PROPOSED-NEW-COMMUNITY-004 | Community | M2 | Simulator integration and artifact handoff |  |  |  |  | DECOMPOSED_REPLACED | NOT_COUNTED | 0 | false |  |
| RETIRED_PARENT | PROPOSED-NEW-COMMUNITY-005 | Community | M2 | SDK build, package and artifact integration |  |  |  |  | DECOMPOSED_REPLACED | NOT_COUNTED | 0 | false |  |
| RETIRED_PARENT | PROPOSED-NEW-COMMUNITY-007 | Community | M3 | Control Plane API contract and compatibility |  |  |  |  | DECOMPOSED_REPLACED | NOT_COUNTED | 0 | false |  |
| RETIRED_PARENT | PROPOSED-NEW-COMMUNITY-008 | Community | M3 | Control Plane lifecycle and job/run state |  |  |  |  | DECOMPOSED_REPLACED | NOT_COUNTED | 0 | false |  |
| RETIRED_PARENT | PROPOSED-NEW-COMMUNITY-009 | Community | M3 | Control Plane authorization boundary and policy |  |  |  |  | DECOMPOSED_REPLACED | NOT_COUNTED | 0 | false |  |
| RETIRED_PARENT | PROPOSED-NEW-COMMUNITY-010 | Community | M3 | Control Plane conformance tests |  |  |  |  | DECOMPOSED_REPLACED | NOT_COUNTED | 0 | false |  |
| RETIRED_PARENT | PROPOSED-NEW-COMMUNITY-011 | Community | M4 | Studio workflow and developer integration |  |  |  |  | DECOMPOSED_REPLACED | NOT_COUNTED | 0 | false |  |
| RETIRED_PARENT | PROPOSED-NEW-COMMUNITY-012 | Community | M4 | SDK developer experience and examples |  |  |  |  | DECOMPOSED_REPLACED | NOT_COUNTED | 0 | false |  |
| RETIRED_PARENT | PROPOSED-NEW-COMMUNITY-013 | Community | M5 | Simulator execution and results |  |  |  |  | DECOMPOSED_REPLACED | NOT_COUNTED | 0 | false |  |
| RETIRED_PARENT | PROPOSED-NEW-COMMUNITY-014 | Community | M5 | SDK execution and job/run integration |  |  |  |  | DECOMPOSED_REPLACED | NOT_COUNTED | 0 | false |  |
| RETIRED_PARENT | PROPOSED-NEW-COMMUNITY-016 | Community | M7 | Telemetry and results flow |  |  |  |  | DECOMPOSED_REPLACED | NOT_COUNTED | 0 | false |  |
| RETIRED_PARENT | PROPOSED-NEW-COMMUNITY-018 | Community | M1 | Cross-capability compatibility matrix and version pins |  |  |  |  | DECOMPOSED_REPLACED | NOT_COUNTED | 0 | false |  |
| RETIRED_PARENT | KOS-MIND-003 | Mind | M2 | Context lifecycle and Edge/Hybrid conformance |  |  |  |  | DECOMPOSED_REPLACED | NOT_COUNTED | 0 | false | KOS-MIND-001 accepted |

## 8. Baseline reference (not one of the 51 planning rows)

KOS-MOTION-003, milestone V2-M2-MOTION-002, baseline weight 8 (baseline v10, D-108). Credit 0. It is already inside the V2 baseline and must not be added to the 241 planning points. Motion's main task register has no row for it and Motion has not reported it. Execution status is pending verification of the start record on the branch `docs/start-kos-motion-003`: NOT_STARTED (or READY) if the record only prepares the work, IN_PROGRESS only after the record is merged and says the work started.

## 9. Caveats

- Community I2 to I4 software credit (21/21 tasks, 71/71 weight) is not safety clearance. The KOS-I3 and KOS-I4 human safety reviews are closed (gate records C014 and C015, 2026-11-20) and KOS-CI-001 is closed (gate record C011), but those closures cover the software contract only, and physical actuator deployment remains blocked.
- kritva-core/planning is authoritative for Core planning.
- Per-repo status.json files lag their repositories; use task registers and the frozen baseline.
- Dependencies (KRP-M0-002, owner-proposed from plan order): rows marked `PROPOSED: <ID>` depend on the previous row in the same repository and ID series (a -02 child depends on its -01); `PROPOSED: none` marks the first row of a repository. Rows with an earlier recorded dependency (KOS-MIND-003 children, KOS-MIND-007) are unchanged. The proposals are planning input, not baseline dependencies; they are confirmed or corrected when each task's criteria are made concrete.

## 9. M0 rows moved to the baseline (D-117)

The ten M0 planning rows were removed from the counted register when baseline v11 added them as baseline tasks, so no weight is counted twice. Weights and low-high ranges are unchanged (34 [24-44]). They earn no credit until completed with approval and CI evidence. Exception (D-119, 2026-11-08): the owner waived the Community mailbox test, so KOS-COMMUNITY-M0-001 was descoped and removed from baseline v12; it was not tested, accepted or credited, and the nine remaining M0 baseline tasks weigh 32.

| Baseline task | Former register row | Repo | Baseline milestone | Weight | Range |
|---|---|---|---|---:|---|
| KRP-M0-001 | PROPOSED-NEW-PROGRAM-001 | Program | V2-M0-PROGRAM-001 | 5 | 4-6 |
| KRP-M0-002 | PROPOSED-NEW-PROGRAM-003 | Program | V2-M0-PROGRAM-001 | 4 | 3-5 |
| KRP-M0-003 | PROPOSED-NEW-PROGRAM-004 | Program | V2-M0-PROGRAM-001 | 3 | 2-4 |
| KRP-M0-004 | PROPOSED-NEW-PROGRAM-005 | Program | V2-M0-PROGRAM-001 | 3 | 2-4 |
| KF-CORE-M0-001 | PROPOSED-NEW-CORE-001 | Core | V2-M0-CORE-001 | 5 | 4-6 |
| KOS-COMMUNITY-M0-001 (descoped, D-119) | PROPOSED-NEW-COMMUNITY-001 | Community | V2-M0-COMMUNITY-001 | 2 | 1-3 |
| KOS-SENSE-M0-001 | PROPOSED-NEW-SENSE-001 | Sense | V2-M0-SENSE-001 | 3 | 2-4 |
| KOS-MIND-M0-001 | PROPOSED-NEW-MIND-GOV-001 | Mind | V2-M0-MIND-001 | 3 | 2-4 |
| KOS-MOTION-M0-001 | PROPOSED-NEW-MOTION-001 | Motion | V2-M0-MOTION-001 | 3 | 2-4 |
| KOS-SKILL-M0-001 | PROPOSED-NEW-SKILL-GOV-001 | Skill | V2-M0-SKILL-001 | 3 | 2-4 |

## 10. Rows moved to the baseline in v13 (D-125)

The planning row KOS-MIND-001 was removed from the counted register when baseline v13 added it as a baseline task, so no weight is counted twice. Title, weight and range are unchanged. It earns no credit until it is completed with an approval and CI evidence.

| Baseline task | Former register row | Repo | Baseline milestone | Weight | Range |
|---|---|---|---|---:|---|
| KOS-MIND-001 | KOS-MIND-001 | Mind | V2-M1-MIND-001 | 5 | 4-6 |

## 11. New SDK planning rows (D-153)

Eight planning rows added by D-153, each with the register ID PROPOSED-NEW-SDK-nnn for the kritva-sdk repository task KOS-SDK-nnn of the same number (the planning inventory keeps the KOS-SDK IDs; registers and inventory stay separate records) (owner approval 2026-11-26: "I approves 40 more weight for program due to SDK task addition"); the six D-109 SDK rows above moved to the SDK repository under D-151 with their IDs and weights unchanged. Each new row is APPROVED_PLAN with credit 0: planning weight is not implementation progress and earns no credit before an approved baseline task, approval and accepted evidence (D-109). PROPOSED-NEW-SDK-004, 006, 007 and 009 are conditional on the approvals named in their dependencies; PROPOSED-NEW-COMMUNITY-012-01 and 012-02 are conditional and 014-01 and 014-02 are deferred (D-152). The repository task KOS-SDK-002 (package foundation) is the evidence anchor for PROPOSED-NEW-COMMUNITY-005-01 and 005-02 and has no row of its own (D-152); no row here is credited for it. Boundaries: PROPOSED-NEW-SDK-001 is the API design and 012-01 the later developer API and CLI implementation; PROPOSED-NEW-SDK-004 is the generic client and 014-01 owns job lifecycle operations.

| record_type | id | repo | milestone | title | parent_id | weight_point | low | high | plan_state | execution_status | credit | counted | dependencies |
|---|---|---|---|---|---|---:|---:|---:|---|---|---:|---|---|
| PLANNING_TASK | PROPOSED-NEW-SDK-004 | SDK | M3 | Control Plane client and transport foundation (excludes job operations; conditional on an approved Control Plane API) |  | 5 | 3 | 8 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: approved Control Plane API and security model |
| PLANNING_TASK | PROPOSED-NEW-SDK-009 | SDK | M3 | Motion, Mind and Skill adapters (conditional on approved, tagged component contracts) |  | 6 | 4 | 8 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: approved, tagged Motion, Mind and Skill contracts |
| PLANNING_TASK | PROPOSED-NEW-SDK-006 | SDK | M5 | Simulation adapter only (examples stay with PROPOSED-NEW-COMMUNITY-012-02; conditional on an approved simulation interface) |  | 4 | 3 | 5 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: approved simulation interface |
| PLANNING_TASK | PROPOSED-NEW-SDK-007 | SDK | M7 | Telemetry and event interfaces only (result retrieval stays with PROPOSED-NEW-COMMUNITY-014-02; conditional on an approved telemetry or event contract) |  | 4 | 3 | 5 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: approved telemetry and event contracts |
| PLANNING_TASK | PROPOSED-NEW-SDK-008 | SDK | M8 | Security, compatibility and release readiness |  | 6 | 5 | 7 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-SDK-001, PROPOSED-NEW-SDK-003, PROPOSED-NEW-SDK-005 |

## 12. Rows moved to the baseline in v16 (D-155)

Four planning rows were removed from the counted register when baseline v16 added the SDK tasks KOS-SDK-001, KOS-SDK-002 and KOS-SDK-003 as baseline tasks, so no weight is counted twice. 18 weight [14-23] moved; total plan weight is unchanged. KOS-SDK-002 is ONE baseline task and acceptance unit that replaces the two D-109 rows 005-01 and 005-02 (4 + 4 = 8, range 6-10), as D-155 records (it supersedes the D-152 clauses that kept the two rows as separate acceptance units). The two rows are retired into KOS-SDK-002; they are not deleted and not completed, and their scope earns credit once, on KOS-SDK-002, only after an approved baseline task, an approval PASS and CI evidence on the approved commit. Weights and ranges are otherwise unchanged. The six remaining SDK rows of D-153 (005, 004, 009, 006, 007 and 008) and the D-109 rows 012-01, 012-02, 014-01 and 014-02 stay in the register.

| Baseline task | Former register row(s) | Repo | Baseline milestone | Weight | Range |
|---|---|---|---|---:|---|
| KOS-SDK-001 | PROPOSED-NEW-SDK-001 | SDK | V2-M1-SDK-001 | 4 | 3-5 |
| KOS-SDK-002 | PROPOSED-NEW-COMMUNITY-005-01 and PROPOSED-NEW-COMMUNITY-005-02 | SDK | V2-M2-SDK-001 | 8 | 6-10 |
| KOS-SDK-003 | PROPOSED-NEW-SDK-003 | SDK | V2-M2-SDK-001 | 6 | 5-8 |

## 13. Rows moved to the baseline in v17 (D-161)

One planning row was removed from the counted register when baseline v17 added the SDK task KOS-SDK-005 as a baseline task, so no weight is counted twice. 5 weight [4-6] moved; total plan weight is unchanged. No D-109 row is replaced or retired. Credit is 0 until the task is reported COMPLETE with evidence and approved.

| Baseline task | Former register row | Repo | Baseline milestone | Weight | Range |
|---|---|---|---|---:|---|
| KOS-SDK-005 | PROPOSED-NEW-SDK-005 | SDK | V2-M3-SDK-001 | 5 | 4-6 |

## 14. New Studio planning rows (D-170)

Three planning rows added by D-170 for the kritva-studio tasks KOS-STUDIO-001, 002 and 003, each with the register ID PROPOSED-NEW-STUDIO-nnn for the task KOS-STUDIO-nnn of the same number (registers and inventory stay separate records). 14 weight [11-19] is new; the owner approves it when he merges the D-170 pull request. The two D-109 Studio rows PROPOSED-NEW-COMMUNITY-011-01 and 011-02 (9 weight) moved from Community to Studio with their IDs, weights and M4 milestone unchanged; they are not new weight and no Community total counts them any more. KOS-STUDIO-004 has no row of its own: its scope is carried by those two rows (D-169), so no acceptance criterion is weighted twice. Each new row is APPROVED_PLAN with credit 0 and is a planning anchor: the M1, M2 and M3 values are register milestone columns, not approved allocations of KOS-STUDIO-002 or 003 to a repository milestone, and APPROVED_PLAN is a register state that does not approve the repository task, which stays PROPOSED in kritva-studio until the owner approves it. Row 003 is conditional: it may be completed against available, approved interfaces (the Sense contract and the SDK boundary); integration with a capability whose contract is not approved stays blocked or deferred.

| record_type | id | repo | milestone | title | parent_id | weight_point | low | high | plan_state | execution_status | credit | counted | dependencies |
|---|---|---|---|---|---|---:|---:|---:|---|---|---:|---|---|
| PLANNING_TASK | PROPOSED-NEW-STUDIO-002 | Studio | M2 | Workspace and project lifecycle |  | 5 | 4 | 7 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-STUDIO-001 |
| PLANNING_TASK | PROPOSED-NEW-STUDIO-003 | Studio | M3 | Capability discovery and integration (conditional on approved contracts and the SDK boundary; unapproved capabilities stay blocked or deferred) |  | 5 | 4 | 7 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: PROPOSED-NEW-STUDIO-001 |

## 15. New Community planning row (D-201)

One planning row added by D-201 for the Community-owned Sense-to-Motion simulation harness (software and simulation only, DEP-004). 5 weight [4-6] is new; the owner approves it when he merges the D-201 pull request. The row is APPROVED_PLAN with credit 0: planning weight is not implementation progress and earns no credit before an approved baseline task, approval and accepted evidence (D-109). It does not map SW-DEMO-05 to M5; a mapping needs its own owner decision and hash (D-177).

| record_type | id | repo | milestone | title | parent_id | weight_point | low | high | plan_state | execution_status | credit | counted | dependencies |
|---|---|---|---|---|---|---:|---:|---:|---|---|---:|---|---|
| PLANNING_TASK | PROPOSED-NEW-COMMUNITY-019 | Community | M5 | Sense-to-Motion simulation harness in kritvaos-community (software and simulation only) |  | 5 | 4 | 6 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: kritva-sense tag v0.2.0 and kritva-motion v0.1.0 preview tag (D-190) |

## 16. Rows moved to the baseline in v19 (D-220)

Five planning rows were removed from the counted register when baseline v19 added them as baseline tasks under three new repository milestones, so no weight is counted twice. 21 weight [16-26] moved; total plan weight is unchanged. No D-109 row is replaced or retired. Credit is 0 until each task is reported COMPLETE by its exact task ID with evidence and approved.

| Baseline task | Former register row | Repo | Baseline milestone | Weight | Range |
|---|---|---|---|---:|---|
| PROPOSED-NEW-COMMUNITY-002 | PROPOSED-NEW-COMMUNITY-002 | Community | V2-M1-COMMUNITY-001 | 4 | 3-5 |
| PROPOSED-NEW-COMMUNITY-018-01 | PROPOSED-NEW-COMMUNITY-018-01 | Community | V2-M1-COMMUNITY-001 | 4 | 3-5 |
| PROPOSED-NEW-COMMUNITY-018-02 | PROPOSED-NEW-COMMUNITY-018-02 | Community | V2-M1-COMMUNITY-001 | 4 | 3-5 |
| KOS-SKILL-001 | KOS-SKILL-001 | Skill | V2-M1-SKILL-001 | 5 | 4-6 |
| KOS-STUDIO-001 | PROPOSED-NEW-STUDIO-001 | Studio | V2-M1-STUDIO-001 | 4 | 3-5 |

## 17. Row retired in v20 (D-222)

One planning row was removed from the counted register when baseline v20 added KOS-SIM-003 (simulation artifact interface, manifest and versioning, 5 weight), because D-206 gave the simulator artifact interface to the SIM workstream and the two rows covered the same interface. 5 weight [4-6] left the counted register and is not moved into the baseline: KOS-SIM-003 carries its own weight, so total plan weight does not count the interface twice. `PROPOSED-NEW-COMMUNITY-004-02` now depends on KOS-SIM-003. Credit is 0 until each SIM task is reported COMPLETE by its exact task ID with evidence and approved.

| Retired row | Replaced by | Repo | Weight | Range |
|---|---|---|---:|---|
| PROPOSED-NEW-COMMUNITY-004-01 | KOS-SIM-003 | Community | 5 | 4-6 |

## 18. New Core and Mind planning rows (D-232, D-234)

Two planning rows added on 2026-12-13 from the Architecture Gap Closure work (D-228, D-230), after alignment with ChatGPT, advisory only. PROPOSED-NEW-CORE-004 is the interface-only platform security contract directed by D-230; D-232 authorizes its design phase only, and implementation waits for a later Owner approval of the design record and criteria. PROPOSED-NEW-MIND-009 is the register row for kritva-mind task KOS-MIND-009 (the two Mind items left by the joint review kritva-mind#48), authorized by D-234. 10 weight [7-13] is new; the Owner approves it when he merges the D-232 to D-234 pull request. Both rows are APPROVED_PLAN with credit 0: planning weight is not implementation progress and earns no credit before an approved baseline task, approval and accepted evidence (D-109).

| record_type | id | repo | milestone | title | parent_id | weight_point | low | high | plan_state | execution_status | credit | counted | dependencies |
|---|---|---|---|---|---|---:|---:|---:|---|---|---:|---|---|
| PLANNING_TASK | PROPOSED-NEW-CORE-004 | Core | M3 | Platform security contract, interface only (D-230) |  | 8 | 6 | 10 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: none |
| PLANNING_TASK | PROPOSED-NEW-MIND-009 | Mind | M2 | Mind SEMANTICS section 4 wording and shared version-constraint fixtures (kritva-mind#48 items 4 and 6) |  | 2 | 1 | 3 | APPROVED_PLAN | NOT_STARTED | 0 | true | PROPOSED: none |
