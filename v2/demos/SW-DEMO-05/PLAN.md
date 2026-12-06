# SW-DEMO-05 Robotics Runtime plan

**Status:** DRAFT. Not owner-approved. A planned procedure is not authorization to execute it.
**Register entry:** `v2/tracking/demo_register.json`. Mapping, readiness and progress live there and in the generated views, not here.

This plan carries no dates, percentages or weights. The target milestone is named by ID only (D-183).

## 1. Purpose and audience

Robotics Runtime follows SDK / Build in the plan of record (D-184). The demo is software only. It shows Sense and Motion contract behaviour in simulation, using the approved mapping (D-180) as its task scope.

## 2. Scope and non-goals

In scope: the Sense contract and reference implementation work and the Motion command and state contract with its software-only validator, lifecycle engine, execution backend interface, scripted simulator and in-memory stores, as covered by the mapped Sense and Motion tasks.

Not in scope, and not claimed: a Motion runtime process, durable storage, an event transport, the Core security interface, a real backend, actuators, hardware, and any physical or safety validation. Passing tests is software evidence only. The mapped tasks are a runtime slice, not a complete integrated capability chain.

## 3. Architecture traceability

| Element or boundary | Source | State | Demo consequence |
|---|---|---|---|
| Motion owns the command and state contract: lifecycle, units, limits, feedback, timeout, cancellation, fault behaviour | `kritva-motion` README | VERIFIED | The demo shows contract behaviour, not device behaviour |
| Motion contract is a draft carrying a provisional preview tag (D-190), not a release | `kritva-motion` README | VERIFIED | Describe the interface as provisional |
| Reference validator, lifecycle engine, backend interface, scripted S1 simulator, driver and in-memory stores exist, all in memory and standard library only | `kritva-motion` README | VERIFIED as implemented | Simulation steps can be shown |
| No Motion runtime process, durable storage, event transport, Core security interface or real backend | `kritva-motion` README | VERIFIED as not implemented | Must be stated in the demo |
| Some conformance IDs are DEFERRED and never counted as passed | `kritva-motion` README, conformance manifest | VERIFIED | Do not claim full conformance |
| Motion architecture draft is PROPOSED, not approved | `kritva-motion` README | VERIFIED | Do not describe the architecture as approved |
| Sense contract and reference implementation (pinned v0.2.0 reference used by the SDK) | `kritva-sdk` README, DEP-006 | VERIFIED as existing; pin VERIFIED (D-201) | Sense steps limited to what the pin supports |
| Sense task details for the mapped IDs | `kritva-sense` repository | UNVERIFIED in this plan | Read the Sense repository before the readiness review |
| Simulation interface | DEP-008 | UNRESOLVED | Simulation here means the Motion scripted simulator only |
| Simulation is not physical or safety validation | DEP-004 | VERIFIED | Required statement in the demo |
| Actuator hardware family | `kritva-motion` README | HOLD | Excluded |
| Community Sense-to-Motion harness (PROPOSED-NEW-COMMUNITY-019) | D-201 | PLANNED | Not built. Do not present it as available |

## 4. Planned demo procedure

Steps for a presenter once the demo is owner-approved and the readiness review is complete:

1. State the boundary: software, simulation, contract level.
2. Show a Sense input validated against the pinned contract.
3. Submit Motion commands through admission and show accepted and rejected cases.
4. Run the lifecycle through normal completion, timeout, STOP, HOLD, CANCEL and a fault with recovery in the scripted simulator.
5. Show configuration activation and rollback and the replay of an input journal from the in-memory stores.
6. State what is not implemented (runtime process, durability, transport, security interface, real backend, hardware).

Exact commands come from the Motion and Sense repositories' own test and Makefile targets when the demo is approved. This plan does not restate them.

## 5. Dependencies

| Dependency | Provider | Source | State | Effect on readiness |
|---|---|---|---|---|
| Upstream milestone V2-M3 | Program | register `upstream_milestones` | Context only | An unclosed upstream milestone blocks a READY claim |
| Sense contract pin | kritva-sense | DEP-006 | VERIFIED | Pin is `v0.2.0` (D-201) |
| Sense and Motion exact pins for the Community harness | kritva-sense, kritva-motion | DEP-009 | PLANNED | Applies only once the harness exists |
| Simulation interface | Program | DEP-008 | UNRESOLVED | Limits the demo to the Motion scripted simulator |
| Schedule | `v2/planning/milestones.json` | D-183 | Not copied here | Date questions are answered there only |

## 6. Cross-program dependencies

None identified.

## 7. Evidence expected

CI evidence for the Sense and Motion test, conformance and scenario runs at a named revision; owner approval records for the mapped tasks; the readiness review record described in the register rules. Evidence is recorded in the register and decision records, not in this file.

## 8. Open questions and blockers

- The mapping covers Sense and Motion tasks only. D-201 adds the planning task PROPOSED-NEW-COMMUNITY-019 for a Community harness. Mapping v2 comes only after the task and the scenario exist, with its own owner decision and hash (D-177). This plan does not assume it.
- Some Motion tasks may still be awaiting owner acceptance. Their state is read from the register, not from this file.
- A real Motion runtime is not planned in this slice. If the demo is expected to show one, that is a scope change for the owner.

## 9. Approval

Decision that approves this plan: none yet.
