# Mechanical Workstream Reopening and Repository Registration Proposal

| Field | Value |
|---|---|
| Status | PROPOSED — for Owner review; not effective until approved and merged |
| Owner decision authority | Program Owner |
| Scope | `MECHANICAL` parent workstream and robot-level execution repository |
| Related records | D-003, D-052, D-244; `KritvaOS/kritva-mechanical` issues #96–#100 |
| Proposed child workstream | `ROB_MECH` |
| Proposed task prefix | `ROB-MECH` |

## 1. Decision requested

The Owner is asked to replace the blanket program-level mechanical HOLD in D-003 with an activity-gated policy. The intent is to let planned and approved mechanical engineering work proceed without treating that change as permission to procure, manufacture, assemble, energize, physically test or deploy hardware.

If approved, this decision will:
1. Remove the blanket `hold: true` state from the parent `MECHANICAL` workstream.
2. Permit digital and analytical engineering work in the mechanical workstream, subject to normal task registration, review, evidence and safety requirements.
3. Register `KritvaOS/kritva-mechanical` as the `ROB_MECH` execution workstream, rolling up to `MECHANICAL`, with task prefix `ROB-MECH`.
4. Keep V2-M6 LAB & ROBOT on HOLD. This proposal does not satisfy or waive the V2-M6 reopening criteria.
5. Keep the activity-specific restrictions in section 3.

This is a proposal, not an effective authorization. No registry, pipeline, baseline, approval or gate record changes until the Owner approves the decision and the implementation PR is merged.

## 2. Work permitted under the reopened workstream

Subject to an approved task and its acceptance criteria, the following engineering activities may proceed:
- Requirements, architecture, interface definition and engineering documentation.
- Parametric CAD creation, modification and rebuild for engineering purposes.
- Mechanical design, joint/interface definition, kinematics, actuator and gearbox sizing/selection studies.
- Engineering calculations, mass properties, tolerance studies, interference/clearance analysis, FEA and simulation.
- Engineering BOMs and design-analysis reports; these are not released product or procurement BOMs.
- Electrical schematic, PCB and signal/power-interface engineering when assigned to an appropriately scoped task and reviewed by qualified electrical reviewers.
- Software-only and simulation-based validation.

This proposal authorizes engineering work only. It does not select a robot architecture, close CP3/CP4/G4, accept the Rev6 package, or turn a preliminary design into a released design.

## 3. Activity-specific approvals that remain mandatory

The following are NOT authorized by lifting the blanket workstream HOLD:

| Activity | Required separate authorization |
|---|---|
| Supplier quotations, purchase commitments, procurement or spending | Written Owner approval for the specific scope and budget |
| Manufacturing drawings, release-to-manufacture package | Separate design-release decision and qualified independent review |
| Fabrication, machining, PCB manufacture or other production | Written fabrication authorization, approved drawings/process and applicable safety/quality controls |
| Prototype build, assembly, installation or physical integration | Separate assembly authorization, approved procedure and safety review |
| Energization, connection to powered hardware or physical operation | Separate electrical/safety authorization and approved test procedure |
| Loaded, endurance or other physical testing | Approved test plan, risk controls, fixtures, qualified supervision and explicit test authorization |
| Deployment or field use | Separate release/deployment approval and applicable safety acceptance |
| Design freeze | Explicit Owner decision after required independent reviews and evidence |

No task status, CAD model, BOM, simulation result, issue closure or PR merge may be interpreted as granting any of these authorizations.

## 4. Relationship to existing decisions and gates

- **D-003:** If this proposal is approved, its blanket mechanical HOLD is superseded only to the extent stated in sections 2 and 3. Historical wording remains unchanged.
- **D-052:** Remains unchanged. Existing actuator-specific decisions and restrictions are not silently broadened by this proposal; any apparent conflict must be resolved explicitly in the implementing decision.
- **D-244:** Remains the specific authorization and historical basis for the Rev6 scope. This proposal does not retrospectively expand D-244 or convert its preliminary package into an accepted design.
- **V2-M6:** Remains HOLD. The program phase gate and the workstream activity policy are distinct controls.
- **Other workstreams:** No change to `ELECTRICAL_POWER`, `ACTUATION_CONTROLS`, `MANUFACTURING_FLEET` or any non-mechanical workstream is implied.

## 5. Proposed repository registration

Add a child execution workstream using the existing actuator-repository pattern:

```json
{
  "id": "ROB_MECH",
  "name": "Robot mechanical (kritva-mechanical)",
  "repo": "KritvaOS/kritva-mechanical",
  "kind": "EXECUTION_WORKSTREAM",
  "effort_owner": false,
  "rolls_up_to": ["MECHANICAL"]
}
```

Add a repository pipeline entry with:
- `repo_id`: `kritva-mechanical`
- `code`: `MECH` (confirm uniqueness during validation)
- `github_repo`: `KritvaOS/kritva-mechanical`
- `workstream_id`: `ROB_MECH`
- `task_prefix`: `ROB-MECH`
- `kind`: `mechanical`
- `baselined`: `false`
- `task_registry.type`: `repo-tasks-md`, path `planning/TASKS.md` (subject to the program's current task-registry schema and gate tooling)
- required approvals and checks aligned with comparable mechanical execution repositories
- `on_hold`: `false` for the execution repository only after the parent policy decision is effective.

The repository registration is not baseline approval. It grants no weight, accepted progress, task credit, milestone completion or release authority. The repository's task register and program planning inventory must be reconciled through the normal onboarding process before task IDs are used for reporting or credit.

## 6. Rev6 corrective-task mapping

After repository registration and task-register acceptance, the mechanical repository proposes:

- `ROB-MECH-053` — Rev6 mechanical corrective engineering. Coordinate the grouped mechanical findings in issues #97 and #98 and the mechanical inputs assigned in #100.
- `ROB-MECH-054` — Rev6 electrical corrective engineering. Coordinate the board findings in issue #99 and the electrical inputs assigned in #100.

Issue #96 remains the coordination parent. The existing grouped issues are retained; do not create duplicate issues. The two task IDs are not registered or credit-eligible merely by appearing in this proposal.

Before implementation starts, each task must have explicit deliverables, dependencies, acceptance criteria, evidence requirements, and qualified independent review. A correction author cannot verify their own correction. Mechanical and electrical verification must be performed by appropriately qualified reviewers independent of the correction author.

## 7. Required implementation sequence

1. Owner approves or changes this policy and the proposed `ROB_MECH` registration.
2. Record the new decision in `v2/DECISIONS.md`, explicitly superseding D-003's blanket hold within the approved scope and preserving V2-M6 and activity-specific gates.
3. Update `v2/tracking/workstreams.json` and `v2/planning/repo-pipeline.json`; validate them with the current program tooling and tests.
4. Reconcile the repository task registry and `v2/tracking/planning_inventory.json` under the current onboarding rules. Do not add tasks to the frozen weighted baseline or assign weights/credit in this step.
5. Update the mechanical repository's registration proposal, task register, acceptance criteria and changelog to cite the merged program decision and registration commit.
6. Only then treat `ROB-MECH-053` and `ROB-MECH-054` as registered task IDs and send the corrective-work instructions.

## 8. Owner confirmations requested

Please approve or amend each item:
1. Lift the blanket `MECHANICAL` workstream HOLD for engineering activities in section 2.
2. Retain the separate approvals in section 3 and keep V2-M6 on HOLD.
3. Register `ROB_MECH` as a child execution workstream rolling up to `MECHANICAL`.
4. Confirm repository code `MECH` and task prefix `ROB-MECH`.
5. Confirm that the program onboarding process should register the repository's task list as planning-only first, with no baseline weights or credit.

Until these confirmations are recorded in an approved program change, the current program records remain authoritative.
