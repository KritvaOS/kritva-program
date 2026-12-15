# D-003 Scope Clarification — Engineering Capability Development

**Status:** PROPOSED — owner decision required  
**Applies to:** Public Kritva program; mechanical workstream  
**Related decisions:** D-003 and D-052  
**Purpose:** Clarify what may progress while the mechanical HOLD remains active. This proposal does not lift, amend, or supersede either decision.

## 1. Decision requested

Approve a narrow distinction between:
1. **Software and engineering-capability development**, which may proceed within the boundaries in this proposal; and
2. **Kritva mechanical design execution and physical realisation**, which remain subject to D-003 and any separately approved exception.

The intent is to avoid treating the HOLD as a programme-wide freeze on software capability work, without weakening the design and safety restrictions that the HOLD establishes.

## 2. Proposed interpretation

D-003 continues to prohibit the mechanical design and realisation activities it names. It does not, by itself, prohibit documentation, source review, software architecture, interface/schema definition, adapter development, orchestration code, or automated tests that use mocks and synthetic test vectors and do not produce or approve a mechanical design.

This is a clarification of the permitted software-development boundary only. It is not permission to perform mechanical engineering design under another name.

## 3. Work that may proceed under this clarification

Subject to existing repository rules, task registration and review requirements:
- Review upstream engineering-skill source code, documentation, dependency declarations and licence terms.
- Define Kritva-owned skill contracts, input/output schemas, version pins, provenance and reproducibility requirements.
- Implement software-only adapters, dispatch/orchestration, validators, manifests and evidence packaging.
- Implement unit and contract tests using mocks, deterministic test doubles and synthetic scalar/vector inputs.
- Test error handling, validation, version mismatch, missing-input and fail-closed behaviour.
- Write design notes, threat/safety boundaries, integration plans and operator/reviewer documentation.
- Build non-design software demonstrations that return clearly labelled mock results and cannot be mistaken for engineering approval.

For the engineering-skill integration proposal, this permits the software integration layer and its mocked test harness to be developed. It does not permit invoking CAD, geometry-generation, FEA or other mechanical-design tools to produce engineering outputs.

## 4. Work that remains prohibited

Unless a separate, explicit owner decision changes the applicable scope, the following remain blocked:
- Kritva-specific or generic CAD geometry creation, modification or release.
- CAD automation runs that create or modify geometry, drawings or manufacturing artefacts.
- FEA, simulation or sizing runs that evaluate a proposed Kritva mechanical design or produce design recommendations.
- Motor, gearbox, actuator, linkage, structural or other mechanical design selection or sizing for a Kritva robot.
- Robot/subsystem integration design, design freeze, BOM finalisation, supplier quotations or procurement.
- Fabrication, assembly, prototype construction, loaded testing or physical testing.
- Treating mock, synthetic or software-only results as mechanical verification, safety evidence, design approval or programme acceptance.

A software test may exercise a mock interface or a synthetic input fixture. It must not be used to conceal a real design calculation or to create a substitute design deliverable.

## 5. D-052 and actuator boundary

This proposal does not expand, reinterpret or independently confirm D-052.

Any actuator activity must remain within the exact workstreams and conditions explicitly authorised by D-052, including its owner-confirmation state and the actuator repositories' local gates. This proposal does not authorise additional actuator CAD, fabrication, procurement, loaded testing or physical testing. Where the current program record says an owner confirmation or machine-readable status update is pending, that status remains pending until the owner completes the prescribed action.

## 6. Governance and evidence rules

- The owner remains the decision authority; AI and agent recommendations are advisory.
- `kritva-program` remains the authority for program decisions, approvals, baseline, gates and consolidated status.
- This clarification does not register a repository, workstream, task ID or milestone.
- No provisional `ROB-MECH` identifier becomes a registered task by virtue of this proposal.
- No planning-inventory, baseline, weight, approval, gate-closure, status or progress-credit record changes as a result of this proposal alone.
- Software test results must be labelled software/mock evidence. They do not establish mechanical correctness, manufacturability, reliability, physical performance or safety.
- Any work that crosses from software capability into design execution must stop and obtain a separate owner decision before proceeding.

## 7. Suggested acceptance criteria for this clarification

The clarification is ready to be applied only when the owner explicitly approves all of the following:
1. The software-only permitted scope in section 3 is accepted.
2. The prohibited activities in section 4 remain blocked under D-003.
3. D-052 remains unchanged and is not broadened by this clarification.
4. Existing task, baseline, approval and gate records remain unchanged unless separately authorised.
5. Mechanical repositories update their local instructions only through separately reviewed changes that accurately reference the approved program decision.
6. Any future CAD/FEA/design-execution pilot requires a separate owner decision defining its exact scope, data, tools, safety controls, evidence and exit conditions.

## 8. Explicit non-effects

Approval of this clarification would **not**:
- Lift D-003.
- Close or waive a safety gate.
- Confirm pending D-052 owner actions.
- Authorise CAD, geometry generation, FEA, mechanical sizing or design selection.
- Authorise procurement, fabrication, prototype activity or physical testing.
- Approve the engineering-skill integration specification or any individual skill adapter.
- Accept implementation, grant task credit or change a milestone.

## 9. Proposed decision-log treatment

If approved, add a new append-only decision row referencing D-003 and D-052. The row should record the exact approved software-only boundary and explicitly state that D-003 remains active for mechanical design execution and physical realisation.

Do not edit the meaning of D-003 or D-052. Do not change machine-readable HOLD flags or generated status views until the owner has approved the required follow-up changes and run the prescribed program tooling.

---

**Current disposition:** PROPOSED. No permission changes until the owner records approval in `v2/DECISIONS.md` and authorises any necessary follow-up implementation.