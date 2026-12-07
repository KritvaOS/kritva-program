# V2-M1 Exit Condition 2 — Owner Decision Proposal

**Status:** PROPOSED — not effective unless approved by the Owner through the program decision process.  
**Decision proposed:** D-213  
**Review date:** 2026-12-07  
**Program baseline:** v18 (unchanged)  
**Program main at proposal:** `5f0ce415213bf33a69da759fb17f23a1849acc04` (PR #264 merge)  
**Authoritative criterion:** `v2/planning/milestones.json`, V2-M1 exit condition 2.

## 1. Decision requested

The formal condition is:

> Contract task 001 of each required platform/capability repository (Core, Sense, Motion, Mind, Skill) reviewed and tagged v0.1.0.

D-209 makes all five repositories mandatory. The five annotated `v0.1.0` tags now exist and their annotated tag objects and peeled targets have been re-read from GitHub.

**Recommended Owner disposition:** approve the M1-specific evidence interpretation below. For V2-M1 exit condition 2 only, accept the five repository-specific review/preview records and exact annotated `v0.1.0` tags as satisfying “reviewed and tagged”, while preserving every draft, waiver, provisional, not-independent, not-implemented and pending-central-approval qualification. In particular, explicitly accept the Core draft-contract review evidence for this M1 gate even though Core central approval remains pending.

This is a milestone evidence interpretation, not normative contract approval, task acceptance, central task approval, release approval, independent review, or credit.

## 2. Proposed decision text (D-213)

1. **Interpretation.** For V2-M1 exit condition 2 only, “reviewed and tagged `v0.1.0`” is satisfied where the required repository has an immutable contract/specification package, an Owner review or an Owner-approved review disposition recorded for that package, an annotated `v0.1.0` tag pointing to the identified evidence commit, required repository check evidence, and explicit disclosure of draft status, waivers, provisional sections and deferred/unimplemented work. A preview tag is acceptable where the applicable Owner decision expressly adopts that M1-specific interpretation.
2. **Sense.** Accept `KOS-SENSE-001` as satisfying the condition on the approved Sense contract `0.1.0`, the Owner-approved review/acceptance record and the annotated `v0.1.0` tag. Its 0.x change-control status and interim D-047 review qualification remain as recorded.
3. **Mind.** Accept `KOS-MIND-001` under the M1-specific preview interpretation already approved by D-182. The draft status, seven conditional waivers (AC-003, AC-005, AC-007 through AC-011), deferred tests and non-independent D-047 review remain unchanged. No normative contract approval or waiver removal is implied.
4. **Motion.** Accept `KOS-MOTION-001` under the M1-specific preview interpretation approved by D-190. Contract revision 6 remains DRAFT; section 16 remains PROVISIONAL; the review remains interim D-047 and not independent. The tag is not a stable release, does not freeze section 16 and does not establish a Core identity/authorization interface.
5. **Skill.** Accept the D-195 section 3B preview package under D-211. The merged specification package, REV-008 chronology, required checks, completion record and annotated preview tag are the evidence. `KOS-SKILL-001` remains IN_PROGRESS; its unit, integration and regression implementation gates remain NOT_IMPLEMENTED. No runtime or normative upstream interface is approved.
6. **Core.** For this M1 gate only, accept the existing `KF-CORE-M0-001` artifact designated by D-212 and its annotated `v0.1.0` preview tag as the required Core review/tag evidence. The Owner's existing review/acceptance under interim D-047 roles and the D-212 content review are the review basis. The contract's `DRAFT for owner approval` line remains unchanged; central approval remains pending; the mismatch-failure path remains un demonstrated. This decision explicitly accepts those limitations for the M1 evidence gate only. It does not approve the contract text under Core section 9, complete the Core task, resolve its central approval, or change its M0 identity/mapping.
7. **Review independence.** The existing reviews were conducted under interim D-047 roles and are not independent. This decision does not relabel them as independent or claim independent safety/security review. It accepts the recorded Owner-review evidence only for this M1-specific condition.
8. **No hidden passes.** Waived criteria remain WAIVED, provisional sections remain PROVISIONAL, unimplemented test gates remain NOT_IMPLEMENTED, and pending central approvals remain pending. None is converted to PASS by this decision.
9. **No other change.** No contract text or pin, task ID, task status, task acceptance, central approval, baseline, weight, credit, release state, milestone date, exit-condition wording, or `closure_record` changes. No runtime, implementation or stable release is authorized.
10. **Closure boundary.** If this decision is approved, exit condition 2 is satisfied for V2-M1 on the evidence and limitations above. V2-M1 remains open until the other formal exit conditions are confirmed in the global integrated review and the Owner approves the global V2-M1 completion record.

## 3. Five-repository evidence ledger

All tag objects and peeled targets below were fetched directly from GitHub on 2026-12-07. The `object.sha` of each annotated tag object is the peeled target shown.

| Repository | Task/artifact | Annotated tag object | Peeled target | Review basis and retained limitation |
|---|---|---|---|---|
| Core | `KF-CORE-M0-001` (M0 task; M1 reference under D-212) | `656729d7fc8d91d6a2e98efac2ba4c1dcc497de9` | `8ac173f8a331ed15e3180126d199482040b70964` | Core PR #17 Owner acceptance under interim D-047 roles; D-212 designates the artifact. Contract remains DRAFT; central approval pending; mismatch-failure path not demonstrated; review not independent. |
| Sense | `KOS-SENSE-001` | `d8c6a4142863c3564798bb244b1b9f8c227a7ef1` | `07c48d5398bea19e58f7bd4c7a5af55041b28df5` | Contract status says APPROVED; task accepted with central approval A076; Owner review under interim D-047, not independent. |
| Motion | `KOS-MOTION-001` | `1be4e651061ac8e701c26b3ba8d188a10b1bff18` | `4e072fd085d60cee6ef9361a64cbc716fa709db9` | D-190 M1 preview interpretation; DRAFT revision 6; section 16 PROVISIONAL; D-047 review not independent. |
| Mind | `KOS-MIND-001` | `05e2026bd1458f1e9beaddcc6ec571865044c3ca` | `8cc33291919ce5599d60351d0cf181ea19cdf0ff` | D-182 M1 preview interpretation; seven criteria conditionally WAIVED; contract draft; D-047 review not independent. |
| Skill | `KOS-SKILL-001` | `3d84269ca17bb479c6fb6443a804900ee9db63cd` | `1608385158ae478b43ed080280bffb5f4ff7e97a` | D-195 section 3B and D-211; draft preview package; task IN_PROGRESS; unit/integration/regression gates NOT_IMPLEMENTED; D-047 review not independent. |

### Core pin evidence

- Contract pin commit: `71a82e9b6e2ec3c6155270391adaa30e7751c1b9`.
- Pinned SHA-256: `b57e24ba9771b0d156a352ed88aeb0462123af3bf14e0b23b9ecb18a07127021`.
- Core PR #17 merge commit/tag target: `8ac173f8a331ed15e3180126d199482040b70964`.
- Existing contract-pin-check run: `42398261494` PASS; the mismatch-failure path was not demonstrated.
- PR #17 merge checks: `42457390125`, `42457390126`, `42457390095`, `42457390052`, `42457390086`, `42457390045` all PASS as recorded in D-212.

## 4. Existing Owner decisions this proposal relies on

- **D-081:** Sense contract approval and KOS-SENSE-001 central acceptance.
- **D-113 / D-118:** Core contract pin decision and approved V2-M0 closure; the closure record reports the pin check PASS with the mismatch-path limitation.
- **D-182:** Mind preview tag satisfies the M1 review/tag requirement; does not approve the Mind contract or remove waivers.
- **D-190:** Motion preview tag satisfies the M1 requirement; section 16 stays PROVISIONAL and the contract remains draft.
- **D-195:** Skill section 3B preview interpretation and its six conditions.
- **D-209:** all five repositories are mandatory for condition 2.
- **D-211:** effective Skill post-package preview decision and corrected target.
- **D-212:** Core artifact identity and preview-tag target; explicitly retains the DRAFT wording and pending central approval.
- **PR #264:** merged integrated V2-M1 exit review, which recommends an explicit Owner disposition before global closure.

## 5. Alternatives for the Owner

| Choice | Effect |
|---|---|
| **A — Approve the proposed M1-specific preview interpretation (recommended)** | Condition 2 is satisfied for M1 using the five evidence packages and retained qualifications. This does not grant task credit, central approval, stable release or milestone closure. |
| **B — Do not accept Core's present review evidence** | Condition 2 remains OPEN. The Owner must specify the Core remediation required (for example, formal approval of the pinned contract text under section 9, a new pin and decision, and/or additional review evidence). Do not infer or implement that remediation from this proposal. |

**Approval mechanism:** the Owner's merge of the PR containing D-213 approves choice A and makes D-213 effective. If choice B is preferred, do not merge this proposal as written; amend it to record the chosen remediation and its authority.

## 6. Explicit non-claims

This proposal does not state that:
- all five contracts are stable, fully approved or released;
- every underlying task is complete or centrally approved;
- Mind's waivers are PASS;
- Motion or Skill provisional interfaces are frozen;
- Skill's unimplemented gates pass;
- Core's central approval or contract section 9 approval has been completed;
- any review was independent;
- physical, hardware or safety validation occurred;
- V2-M1 is closed.

The global milestone `closure_record` must remain null until a separate Owner-approved completion record is merged.
