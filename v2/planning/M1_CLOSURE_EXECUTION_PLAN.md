# V2-M1 STUDIO: Closure Execution Plan

**Status:** PROPOSED — execution guidance for owner review; not an approval, baseline amendment, schedule reforecast, task acceptance, or milestone completion record.

**Plan owner:** Dinesh (program owner)  
**Milestone:** `V2-M1` — STUDIO  
**Current approved target:** 2026-12-31 (D-160, 2026-11-27; replaces the withdrawn D-076 M1 date)  
**Baseline reference:** approved baseline v18  
**Status snapshot reviewed:** `v2/tracking/STATUS_VIEW.md`, generated 2026-12-05T16:43:54Z (after the source refreshes of pull requests 227 and 228)  
**Revision:** 4 (2026-12-07) applies Owner decision D-209: approves Skill AC-001 through AC-006 and makes Core task-001 review/tag verification an explicit additional M1 gate. It retains the separation of non-gating Community and Studio planning rows. Revision 3 and earlier remain in the history of this file.

## 1. Purpose

This plan defines a controlled, evidence-led route to verify the formal V2-M1 exit conditions and complete the milestone review. It distinguishes required exit evidence from separate Owner-discretionary planning rows and describes the completion-record process.

The plan is intentionally limited to the approved M1 scope and the M1 exit conditions already recorded in `v2/planning/milestones.json`. It does not create tasks, change task weights, grant credit, approve acceptance criteria, change the frozen baseline, or authorize implementation in another repository.

## 2. Current position

The 2026-12-05 generated status view reports:

| Measure | Snapshot |
|---|---:|
| M1 accepted | 4 of 9 tasks |
| M1 accepted weight | 19 of 40 |
| Remaining | 5 tracked planning/status rows |
| Remaining weight | 21 |

The five rows shown in the M1 tracking block are:

| Repository | Task ID | Current status | Weight | Governance disposition in this plan |
|---|---|---:|---:|---|
| Community | `PROPOSED-NEW-COMMUNITY-002` | NOT_STARTED | 4 | Owner-discretionary planning row; not a formal M1 exit condition |
| Community | `PROPOSED-NEW-COMMUNITY-018-01` | NOT_STARTED | 4 | Owner-discretionary planning row; not a formal M1 exit condition |
| Community | `PROPOSED-NEW-COMMUNITY-018-02` | NOT_STARTED | 4 | Owner-discretionary planning row; not a formal M1 exit condition |
| Skill | `KOS-SKILL-001` | IN_PROGRESS | 5 | Capability contract task; relevant to formal exit condition 2 |
| Studio | `PROPOSED-NEW-STUDIO-001` (KOS-STUDIO-001 in kritva-studio) | NOT_STARTED in the register | 4 | Separate planning row; not a formal M1 exit condition |

This table reports the existing status snapshot only. It does not make every row a mandatory M1 closure gate. In particular, the three Community rows and Studio-001 remain Owner-discretionary planning items: they are not prerequisites for M1 closure under the formal exit conditions in section 3 unless the Owner separately approves a scope/milestone change. This document does not allocate, reallocate, baseline, deallocate, or change the milestone mapping of any task.

The four credited M1 tasks in the snapshot are `KOS-SENSE-001`, `KOS-MIND-001`, `KOS-MOTION-001` and `KOS-SDK-001`. Their existing credit is not reopened by this plan.

**Accounting and scope distinction:** planning approval is not baseline inclusion or task credit. The three Community rows and Studio-001 retain their existing IDs, estimates, register entries, status and credit. No implementation, acceptance, credit, baseline amendment or milestone mapping change is authorized by this plan. Any future decision to execute or baseline those rows must be separately recorded through the Owner/program process.

## 3. Milestone outcome and formal exit conditions

The authoritative V2-M1 outcome in `v2/planning/milestones.json`, as amended by Owner decision D-209, is:

> Studio scope and the capability interfaces it consumes are defined; the first platform and capability contracts (Core, Sense, Motion, Mind, Skill) are reviewed.

The recorded milestone exit conditions are:

1. P0 exit review passed (DEP-001).
2. Contract task 001 of each required platform/capability repository (Core, Sense, Motion, Mind, Skill) reviewed and tagged `v0.1.0`.
3. Studio ownership location (repository or component) decided.

These are the complete formal M1 exit conditions currently recorded. The three Community planning rows and Studio-001 are not additional exit conditions. The milestone completion review must verify each condition against an authoritative decision, review, tag or other immutable evidence. A task marked complete in a status table is not, by itself, proof that an M1 exit condition is satisfied.

## 4. Formal M1 closure path and independent planning work

### 4.1 Formal closure path

The M1 closure review is governed by the three formal exit conditions in section 3, not by the order or presence of optional planning rows in a tracking table.

The formal path is:

1. Verify the P0 exit review evidence for DEP-001.
2. Verify that contract task 001 in each required platform/capability repository (Core, Sense, Mind, Motion and Skill) has been reviewed and tagged `v0.1.0`, using the applicable approved decision/review and immutable tag evidence. Core is an explicit additional M1 verification gate under D-209.
3. Verify the Studio ownership-location decision recorded in D-166, which places Studio in its own repository, `KritvaOS/kritva-studio`.
4. Conduct the milestone review against those conditions and the authoritative evidence.
5. Prepare the M1 completion record and request Owner approval. Do not close the milestone or change `closure_record` without that approval.

The formal exit condition refers to the Studio ownership *location decision*. It does not require completion, baseline inclusion, or credit for `PROPOSED-NEW-STUDIO-001`.

### 4.2 Separate, Owner-discretionary planning work

The following Community rows remain visible in the program's planning/status records, but are not formal M1 exit conditions and are not prerequisites in this closure path:

- `PROPOSED-NEW-COMMUNITY-002` — cross-capability architecture documentation.
- `PROPOSED-NEW-COMMUNITY-018-01` — capability contract inventory and compatibility matrix.
- `PROPOSED-NEW-COMMUNITY-018-02` — automated version and pin compatibility checks.

The rows retain their existing IDs, estimates, status, credit and recorded planning disposition. This plan does not assign them to an execution wave, authorize their implementation, remove them from any register, or change their milestone mapping. Any decision to execute, re-scope, baseline or re-map them requires a separate Owner decision and the corresponding program record.

`PROPOSED-NEW-STUDIO-001` is likewise a separate planning item. It is not required to satisfy the Studio ownership-location exit condition, and its completion or credit is not a prerequisite for M1 closure under the current approved milestone definition.

### 4.3 Skill work and formal contract evidence

`KOS-SKILL-001` remains IN_PROGRESS. Its functional acceptance criteria AC-001 through AC-006 are Owner-approved under D-209 and are normative for the task. Its contract work is relevant to the formal requirement that Skill task 001 be reviewed and tagged `v0.1.0`. Keep M1 scope limited to the contract review/tag evidence required by the milestone; do not pull M2 implementation gates forward or claim unimplemented gates pass.

## 5. Architecture and repository-decision references

Community architecture documentation, if separately authorized by the Owner, must reflect the current recorded repository/placement decisions. This section records the factual references for future use; it does not authorize Community-002 or make it an M1 gate.

- **SDK:** separate repository `KritvaOS/kritva-sdk` (D-149).
- **Studio:** separate repository `KritvaOS/kritva-studio` (D-166); it is not located in the Community repository.
- **Control Plane:** D-205 records the direction that private implementation belongs to Enterprise/RaaS, while the public contract/API surface is the separate `kritva-control-plane-api` repository. This does not itself approve a public API contract or implementation.
- **Sim:** D-206 and D-208 record `kritva-sim` as a separate repository registered under the SIM workstream and attached as a Community submodule. Registration/placement does not mean Community integration is complete, does not select a backend, and does not authorize implementation or V2-M6 scope.

Do not repeat superseded placement statements or infer implementation/approval from repository existence, registration or submodule attachment.

## 6. M1 review and completion procedure

The integrated M1 review must independently verify:

1. DEP-001 P0 exit review evidence.
2. Immutable review and `v0.1.0` tag evidence for task 001 in each required repository: Core, Sense, Mind, Motion and Skill.
3. D-166 as the authoritative Studio ownership-location decision, unless a later Owner-approved decision supersedes it.
4. Consistency between the milestone definition, task evidence, decisions and completion record.
5. Explicit disposition of unresolved items without silently converting optional planning rows into M1 gates.

Community architecture/inventory/automation work and Studio-001 may be considered separately if the Owner authorizes them. Their status must not be used to block or imply satisfaction of the formal M1 exit conditions absent a separately approved milestone change.

The review cannot waive an Owner decision, invent a contract pin, infer approval from a tag alone, or substitute task completion for a formal exit condition.

## 7. Evidence, review and status rules

Apply the approved V2 Acceptance Standard and each repository's own required checks.

For every task, retain:

- Stable task ID and accepted criteria revision.
- PR URL and merge commit SHA.
- Required review references tied to the closing commit.
- Required CI check names, run IDs and results for the exact closing commit.
- Test/fixture evidence and documentation/changelog updates.
- Immutable contract references and any approved decision/waiver references.
- Canonical repository status update.

Use immutable commit SHAs and CI run IDs, not branch names or mutable links, as acceptance evidence. A merge, tag, passing CI run, or status label alone does not close a task or milestone.

A waiver must be explicit, scoped, approved and traceable under the program's waiver process. A waiver is never reported as PASS. Unimplemented gates are never passes. Software evidence does not imply hardware, safety or physical validation.

## 8. Program tracking and baseline controls

- This document is a planning/coordination artifact only.
- Do not edit the frozen baseline, approval ledger, gate-closure ledger or generated status views to make progress appear complete.
- Do not change task IDs, weights, milestone allocation or credit through this plan.
- Before claiming weighted credit for approved-plan work, follow the separate owner-approved baseline amendment process; then satisfy the task DoD and evidence rules.
- Update source repository task/status records through their normal PR process. Regenerate program status outputs using the program's prescribed tooling after approved source changes.
- If execution reveals that a task's scope or acceptance criteria need material change, stop and propose the change to the owner; do not silently expand this plan.

## 9. Milestone completion record

M1 closes only when an approved `COMPLETION_RECORD.md` exists at the authoritative location specified by the program milestone process and `closure_record` is set in `v2/planning/milestones.json` through the owner-approved process.

The completion record must identify:

- Milestone ID `V2-M1` and scope.
- Exact merge/release commits and tag, or an explicit "none" where no release artifact is produced.
- Task-level acceptance disposition and links to immutable evidence.
- P0 exit review evidence (DEP-001).
- Reviewed/tagged `v0.1.0` evidence for contract task 001 of each capability repository, as required by the milestone definition.
- Studio ownership decision reference.
- Required CI run IDs, reviews and approvals.
- Deferred work and its milestone/decision disposition.
- Any approved waiver, clearly marked WAIVED rather than PASS.

Do not create or approve a completion record while any required exit condition is unsupported. The status generator, not a manual edit to `STATUS_VIEW.md`, reports the milestone as closed after the authoritative closure record is approved and recorded.

## 10. Risks and escalation triggers

| Risk | Trigger | Required response |
|---|---|---|
| DEP-001 evidence is ambiguous or unavailable | No authoritative P0 exit-review evidence can be located | Request Owner disposition; do not infer satisfaction from a status label |
| A required Core or capability task-001 contract is not reviewed/tagged | Required review or immutable `v0.1.0` tag evidence is missing | Keep the formal exit condition open; request the relevant repository review/evidence |
| Skill criteria approval is not reflected in the canonical repository record | D-209 is not merged or the Skill criteria file has not been aligned to it | Keep the criteria approval traceable to D-209; do not claim task acceptance from criteria approval |
| Skill contract references are unresolved | No approved immutable dependency reference exists | Record the gap and request Owner disposition; do not invent a pin |
| Studio ownership decision is superseded or unclear | A later Owner-approved decision conflicts with D-166 | Use the latest authoritative Owner decision and update the evidence trail through the program process |
| Optional planning work is mistaken for a formal gate | Community planning rows or Studio-001 are described as required for M1 closure without an approved milestone change | Correct the statement; preserve existing IDs, estimates, baseline, credit and mappings |
| Baseline/credit confusion | Planning-row activity is reported as weighted credit | Correct status/reporting; use the separate Owner-approved baseline amendment and acceptance process |
| Closure is recorded prematurely | Completion record or `closure_record` is changed before formal exit evidence and Owner approval | Keep M1 open; follow the authoritative completion-record process |

## 11. Owner decisions and confirmations required

This plan does not make the following decisions:

- No further approval of the current Skill AC-001 through AC-006 criteria is pending; D-209 approves them as written. A future change requires a separately versioned criteria revision and Owner decision.
- Confirm the authoritative evidence location for DEP-001 (P0 exit review). The required task-001 verification set is Core, Sense, Mind, Motion and Skill under D-209.
- Confirm whether any later Owner-approved decision supersedes D-166 as the Studio ownership-location record.
- Separately decide whether to authorize execution, re-scope, baseline or re-map any of the three Community planning rows. Until such a decision is recorded, they remain non-gating and are not part of this M1 closure execution path.
- Separately decide whether to authorize execution or baseline treatment of Studio-001. Studio-001 is not required for the Studio ownership-location exit condition.
- Approve any baseline amendment and credit change through the existing process; this plan authorizes none.
- Approve the final M1 completion record and milestone closure.

## 12. Proposed working sequence

1. Keep this plan PROPOSED until the Owner reviews and approves it.
2. Resolve the Skill task acceptance-criteria approval checkpoint and assemble the formal task-001 contract review/tag evidence.
3. Verify DEP-001 against the authoritative P0 exit-review evidence; if the evidence location or interpretation is ambiguous, request Owner disposition rather than infer satisfaction.
4. Verify D-166 as the Studio ownership-location decision, checking only whether a later Owner-approved decision supersedes it.
5. Conduct an integrated review against the three formal M1 exit conditions in section 3. Do not include the three Community planning rows or Studio-001 as mandatory exit gates.
6. Prepare the M1 completion record only when all formal exit conditions are evidenced; obtain Owner approval before recording closure.
7. Regenerate and inspect program status outputs using the prescribed tooling after the approved closure record is recorded.

Community-002, Community-018-01, Community-018-02 and Studio-001 are outside this required sequence. Any work on them requires a separate Owner decision; their existing task IDs, estimates, status, credit and milestone mappings remain unchanged by this plan.

## 13. References

- [M1 status view](../tracking/STATUS_VIEW.md)
- [Detailed status](../tracking/STATUS_DETAIL.md)
- [Seven-repository plan register](SEVEN_REPO_PLAN_REGISTER.md)
- [V2 milestone definitions](milestones.json)
- [V2 acceptance standard](ACCEPTANCE_STANDARD.md) (pointer to the current common standard is at the top of that file)
- [Completion record template](templates/COMPLETION_RECORD.template.md)
- [Community architecture](https://github.com/KritvaOS/kritvaos-community/blob/main/ARCHITECTURE.md)
- Program decisions D-166, D-205, D-206 and D-208 (authoritative records in the program decision ledger)
- [Skill task inventory](https://github.com/KritvaOS/kritva-skill/blob/main/planning/TASKS.md)
- [Skill acceptance criteria](https://github.com/KritvaOS/kritva-skill/blob/main/ACCEPTANCE_CRITERIA.md)
