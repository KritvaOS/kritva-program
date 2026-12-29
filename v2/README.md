# Kritva V2 — Program Dashboard

Executive view only. Detail lives in the linked authoritative documents; do not duplicate status numbers here.

> Document state: **DRAFT baseline** created from the planning discussion. Items marked *UNVERIFIED* have not yet been reconciled against GitHub/engineering-repository evidence (see [REPOSITORY_BASELINE.md](REPOSITORY_BASELINE.md)).

## Snapshot

| Item | Value |
|---|---|
| Current phase | Not repeated here: the milestone table and the next milestone are in the generated [tracking/STATUS_VIEW.md](tracking/STATUS_VIEW.md), and the owner-maintained phase is in [tracking/STATUS.md](tracking/STATUS.md) (D-248) |
| Overall health | Not yet assessed — baseline reconciliation pending |
| Accepted progress | Not yet baselined (see [tracking/STATUS.md](tracking/STATUS.md)) |
| Mechanical work | **HOLD**, lifted for the actuator workstreams by D-052 (machine-readable flags pending owner regeneration) |
| Next gate | No phase gate is defined: [GATE_REGISTER.md](GATE_REGISTER.md) is retired (D-245); credit gates are in [tracking/gate_closures.json](tracking/gate_closures.json) |

## Phases (frozen names)

| Phase | Name |
|---|---|
| P0 | FOUNDATION |
| P1 | STUDIO |
| P2 | BUILD & ARTIFACT |
| P3 | CONTROL PLANE |
| P4 | BOOKING & COMMERCIAL |
| P5 | EXECUTION |
| P6 | LAB & ROBOT |
| P7 | LIVE & RESULTS |
| P8 | PRODUCTION |

## Document index

| Document | Responsibility |
|---|---|
| [PROGRAM_PLAN.md](PROGRAM_PLAN.md) | Objectives, scope, governance, phases, planning rules |
| [planning/V2_MILESTONE_PLAN.md](planning/V2_MILESTONE_PLAN.md) | Proposed V2 milestones per phase and repository (D-044); also the repository plan, acceptance standard and pending decision and review queues in [planning/](planning/) |
| [PRODUCT_SCOPE.md](PRODUCT_SCOPE.md) | In/out-of-scope boundaries |
| [PRS.md](PRS.md) | RETIRED (D-245), kept as a record. Product requirements and acceptance expectations |
| [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md) | RETIRED (D-245), kept as a record. System-level components and interactions |
| [PLATFORM_ARCHITECTURE.md](PLATFORM_ARCHITECTURE.md) | RETIRED (D-245), kept as a record. Platform decomposition, deployment boundaries |
| [WORKSTREAM_STATUS.md](WORKSTREAM_STATUS.md) | RETIRED (D-248), kept as a record. Consolidated workstream status; current status per repository is in the generated [tracking/STATUS_VIEW.md](tracking/STATUS_VIEW.md) |
| [ROADMAP.md](ROADMAP.md) | RETIRED (D-245), kept as a record. Phase/milestone sequence and dates |
| [DEPENDENCY_MAP.md](DEPENDENCY_MAP.md) | Provider/consumer dependencies |
| [CRITICAL_PATH.md](CRITICAL_PATH.md) | Schedule-controlling chain |
| EFFORT_ACCOUNTING.md (not yet written) | Estimated vs evidence-backed effort |
| [RISK_REGISTER.md](RISK_REGISTER.md) | RETIRED (D-245), kept as a record. Program risks |
| [GATE_REGISTER.md](GATE_REGISTER.md) | RETIRED (D-245), kept as a record. Phase/milestone gates |
| [REPOSITORY_BASELINE.md](REPOSITORY_BASELINE.md) | RETIRED (D-245), kept as a record. Existing repositories and evidence |
| [REQUIREMENT_TRACEABILITY.md](REQUIREMENT_TRACEABILITY.md) | RETIRED (D-245), kept as a record. Requirement → evidence mapping |
| [DECISIONS.md](DECISIONS.md) | Program decisions log |
| [tracking/STATUS.md](tracking/STATUS.md) | Detailed status and next actions |
| [milestones/](milestones/) | Milestone packages (P0, P1 drafted) |

## Current priorities

1. Reconcile existing engineering repositories → [REPOSITORY_BASELINE.md](REPOSITORY_BASELINE.md) (retired by D-245; kept as a record).
2. Freeze the program baseline (scope, boundaries, phase names, dependencies, risks, gates).
3. Complete the non-mechanical P0 FOUNDATION package, then review its exit gate.
4. Expand P1 STUDIO only after P0 is reviewed.
