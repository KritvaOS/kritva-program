# SW-DEMO-06 Mind / Skill plan

**Status:** DRAFT. NOT_EXECUTABLE. Not owner-approved. This file is a traceability table only. It contains no commands and no code, and it authorizes nothing.
**Register entry:** `v2/tracking/demo_register.json`. Mapping, readiness and progress live there and in the generated views, not here.

This plan carries no dates, percentages or weights. Milestones are named by ID only (D-183).

## 1. Purpose and audience

Show how Mind decisions and Skill execution would connect once their interfaces exist. The demo cannot be run today. This plan records what has to be true first, so that the readiness review has one list to check (D-201).

## 2. Scope and non-goals

In scope: the Mind and Skill capability boundary as the two repositories describe it, and the conditions that gate READY and any execution claim.

Not in scope, and not claimed: any executable procedure, any runtime integration with Sense or Motion, the Control Plane, simulation as physical or safety validation (DEP-004), and hardware.

## 3. Architecture traceability

Every row names a source. A row that reads UNRESOLVED or PLANNED blocks any execution claim.

| Element or boundary | Source | State | Demo consequence |
|---|---|---|---|
| Skill interface approved and carrying a preview tag | `kritva-skill` repository, KOS-SKILL-001 | UNRESOLVED | No Skill step can be shown or described as available |
| KOS-MIND-002 accepted | `kritva-mind` repository, program register | PLANNED | No Mind step can be shown or described as available |
| KOS-MIND-003 and KOS-MIND-004 registered | program register | PLANNED | Later Mind behaviour is out of scope until registered |
| Contract between Mind output and Skill input | `kritva-mind` and `kritva-skill` repositories | UNVERIFIED | Read both repositories at a named revision before the readiness review |
| Simulation interface | DEP-008 | UNRESOLVED | Any simulated step is limited to what an approved interface allows |
| Simulation is not physical or safety validation | DEP-004 | VERIFIED | Required statement in any later demo |
| Hardware demos are on HOLD | D-003, `v2/demos/HARDWARE.md` | VERIFIED | Excluded |

## 4. Planned demo procedure

None. No procedure is planned until the gating rows in section 3 are resolved and the owner approves a plan. A procedure written now would imply the demo can run.

## 5. Dependencies

| Dependency | Provider | Source | State | Effect on readiness |
|---|---|---|---|---|
| Skill interface approved and tagged | kritva-skill | KOS-SKILL-001 | UNRESOLVED | Blocks READY and any execution claim |
| KOS-MIND-002 accepted | kritva-mind | program register | PLANNED | Blocks READY and any execution claim |
| Simulation interface | Program | DEP-008 | UNRESOLVED | Limits any later simulated step |
| Schedule | `v2/planning/milestones.json` | D-183 | Not copied here | Date questions are answered there only |

## 6. Cross-program dependencies

None identified.

## 7. Evidence expected

Owner approval records for the Skill interface and for KOS-MIND-002, CI evidence at named revisions, and the readiness review record described in the register rules. Evidence is recorded in the register and decision records, not in this file.

## 8. Open questions and blockers

- The contract between Mind output and Skill input has not been read for this plan (UNVERIFIED). Whether Mind and Skill are shown together or separately depends on it.
- Mapping this demo needs its own owner decision quoting a hash (D-177). This plan does not assume one.

## 9. Approval

Decision that approves this plan: none yet.
