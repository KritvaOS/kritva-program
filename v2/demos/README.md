# Demo plans (v2/demos)

**Status:** DRAFT index. Owner-maintained prose. Not a status source.

This folder holds human-written demo plans. It does not hold progress, readiness, dates or weights.

## Governance boundary

- The demo register (`v2/tracking/demo_register.json`) and the generated views (`STATUS_VIEW.md`, `STATUS_DETAIL.md`) are the only places that show demo mapping, progress and readiness (D-177, D-199).
- Schedule comes only from `v2/planning/milestones.json` (D-183). Plans here name a milestone by its ID and never copy a date or month.
- Plans here carry no percentages, weights or accepted-progress figures.
- A plan describes intent. A planned procedure is not authorization to execute it, and a plan does not map a demo, claim readiness or earn credit.
- Plans are DRAFT until the owner approves them in a decision.
- Public plans never copy records from the private Enterprise program (D-191): no task IDs, weights, status figures, security details or private evidence. A plan may name the provider program and public contract identifiers only, with owner approval for any state disclosed.

## Demos with a plan

| ID | Demo | Plan | State of the plan |
|---|---|---|---|
| SW-DEMO-02 | SDK / Build | [PLAN.md](SW-DEMO-02/PLAN.md) | DRAFT, not owner-approved |
| SW-DEMO-05 | Robotics Runtime | [PLAN.md](SW-DEMO-05/PLAN.md) | DRAFT, not owner-approved |
| SW-DEMO-06 | Mind / Skill | [PLAN.md](SW-DEMO-06/PLAN.md) | DRAFT, NOT_EXECUTABLE, traceability only |

## Demos without a plan

| ID | Demo | Why there is no plan yet |
|---|---|---|
| SW-DEMO-01 | Studio | Not mapped. Public and private design sources conflict and are not reconciled. |
| SW-DEMO-03 | Control Plane | Not mapped. Capability ownership is open (PD-020). Needs a cross-program dependencies section. |
| SW-DEMO-04 | Developer Experience | Not mapped. SDK-versus-Studio ownership of M4 deliverables needs an owner decision. |
| SW-DEMO-07 | Simulation | Not mapped. Simulation interface is unresolved, and simulation is not physical or safety validation (DEP-004). |
| SW-DEMO-08 | Integrated Platform | Not mapped. Depends on other demos and on the private Enterprise program. |
| HW-DEMO-01 to HW-DEMO-06 | Hardware demos | On HOLD. See [HARDWARE.md](HARDWARE.md). |

Plans for the remaining software demos will follow one at a time, using [the template](templates/DEMO_PLAN.template.md).
