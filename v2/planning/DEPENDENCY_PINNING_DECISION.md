# Dependency and pinning model decision record — D-235

Copyright (c) 2026 Kritva Robotics Private Limited.
SPDX-License-Identifier: Apache-2.0

| Field | Value |
|---|---|
| Decision | D-235 (audit decision question Q-OD-04) |
| Programme | `kritva-program` |
| Scope | How Kritva repositories pin their dependencies: the integration manifest, the pin definition, the first approved integration set, external dependencies and toolchains, and change control |
| Status | Owner-approved; the formal programme decision is recorded in `v2/DECISIONS.md` |
| Approval evidence | Owner message in chat, 2026-12-19 11:54 UTC: "OWNER APPROVAL — Q-OD-04: Dependency and Pinning Model. I approve the complete Q-OD-04 decision package dated 2026-12-19, including all seven decisions. [...] Please treat this message as the controlling Owner decision." |

## Decision, in the Owner's words

> ### 1. Approved decisions
>
> **1. Dependency model: Option C — Hybrid**
> - Each repository retains its own authoritative package manifest and lockfiles for external dependencies.
> - One integration manifest records the approved cross-repository integration set.
> - CI checks internal repository pins, harness pins and SDK provenance against that manifest.
>
> **2. Manifest home: `kritvaos-community`**
> - Community is the authoritative home of the integration manifest and its checker.
> - `kritva-program` and `kritva-audit` must record the Owner decision.
>
> **3. Pin definition**
> - Use a full commit SHA as the immutable identity.
> - Record the release tag alongside the SHA only when that tag resolves to exactly that SHA.
> - If no matching tag exists, record SHA-only.
> - Never treat a tag that points to a different commit as the tag for the selected pin.
>
> **4. First approved integration set**
> - Sense: `v0.2.0`, SHA `543f5743d6ff`.
> - Motion: `v0.1.0`, SHA `4e072fd085d6`.
> - Core: current Community gitlink commit `e437d810add6` (SHA-only for this selected commit unless an exact matching tag exists).
> - Do not move these pins during initial implementation.
>
> Preserve all existing acceptance evidence, including D-201, D-190 and A904–A907. No re-evaluation or alteration of those historical records is authorized by this decision.
>
> **5. Six other gitlinks**
> - Mind, Motion's other references where applicable, SDK, Sense, Skill and Sim gitlinks not included in the approved integration set are registration-only until they join an approved integration slice.
> - Do not align or upgrade them merely to reduce their distance from `main`.
> - Record their registration-only status explicitly in the manifest.
>
> **6. External dependencies and toolchains**
> - Require exact dependency versions.
> - Require hashes wherever the installer supports them.
> - Where hashes are unsupported, record a documented exception and its reason.
> - Pin the Python patch version used by CI.
> - Replace floating `ubuntu-latest` references with an explicit versioned runner label where practical.
> - Pin container images by digest where supported.
> - Document unavoidable runner/image limitations as exceptions rather than claiming full immutability.
>
> **7. Change control**
> - Owner approval is required for integration manifest and approved pin changes under the current interim governance.
> - Bots may open dependency-update PRs.
> - Bots may not approve or merge those PRs.
> - Every update PR must identify old and new references, reason for change, and compatibility evidence.

## Restrictions, in the Owner's words

> - No automatic dependency upgrades.
> - No unapproved pin movement.
> - No changes to the Engineering Contract or its SHA pin.
> - No rewriting of historical approvals, evidence or audit baselines.
> - No changes to unrelated requirements or acceptance criteria.
> - No PR merges on my behalf.
> - Stop and request an Owner decision if implementation requires a change outside this approved scope.

## Notes

- The decision package it approves is the Q-OD-04 decision brief of 2026-12-19, prepared by Claude (advisory only).
- It changes no pin by itself. Implementation follows in staged pull requests, each for Owner review; the first changes no gitlink or dependency.
- It does not change the Engineering Contract or its identity pin, any baseline, approval or acceptance record, or D-190, D-201 and approvals A904 to A907.

## Owner acceptance of the implementation (2026-12-19), in the Owner's words

The Owner accepted the implementation report on 2026-12-19. This records that acceptance, which changes nothing in D-235 above.

> **OWNER ACCEPTANCE — Q-OD-04 IMPLEMENTATION REPORT**
>
> I accept the Q-OD-04 Implementation Report dated 2026-12-19 as technically satisfactory.
>
> The implementation and evidence presented are accepted, subject to the remaining PR merges and verification steps documented in the report.
>
> Please proceed with the following:
>
> 1. Record this Owner acceptance in kritva-audit and kritva-program.
> 2. Preserve the approved integration pins and historical acceptance evidence.
> 3. Continue the documented PR merge sequence.
> 4. Complete the outstanding DCO sign-offs through my own Git identity.
> 5. Revalidate Community #85 against main before enabling blocking enforcement.
> 6. After #85 merges, prepare the required-check configuration for my separate approval.
> 7. Update findings only when their individual acceptance conditions are satisfied.
> 8. Do not mark findings Verified without the required verification evidence.
>
> Do not merge PRs or change repository settings on my behalf.
>
> No redesign or expansion of Q-OD-04 scope is authorized by this acceptance.

State when recorded:

- **kritvaos-community:** `integration/manifest.json` and its enforced check are on `main`, with integration set IS-001 unchanged: Core `e437d810add6` (SHA-only), Sense v0.2.0 `543f5743d6ff` and Motion v0.1.0 `4e072fd085d6`.
- **The check on `main`:** it reports 0 discrepancies.
- **Unchanged:** no approved pin moved, and D-190, D-201 and approvals A904 to A907 are as they were.
- **Still open:** the kritva-sense pinning pull request, the kritvaos-community toolchain exceptions register, and the required-check setting, which waits for the Owner's separate approval.
- **Not an acceptance of any baseline task:** this acceptance accepts the implementation report only.
