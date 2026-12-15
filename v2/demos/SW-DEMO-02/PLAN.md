# SW-DEMO-02 SDK / Build plan

**Status:** DRAFT. Not owner-approved. A planned procedure is not authorization to execute it.
**Register entry:** `v2/tracking/demo_register.json`. Mapping, readiness and progress live there and in the generated views, not here.

This plan carries no dates, percentages or weights. The target milestone is named by ID only (D-183).

## 1. Purpose and audience

The first demo in the plan of record is SDK / Build, for open-source contributors and internal validation. A labelled development preview is acceptable, and the formal date depends on milestone closure (D-184). The demo shows that the Kritva SDK builds reproducibly and that its Sense contract adapters validate data against pinned upstream contracts.

## 2. Scope and non-goals

In scope: building and installing the Python SDK package, the typed errors and compatibility checks, and the Sense stream and frame-graph adapters checked against the pinned upstream reference.

Not in scope, and not claimed: a network client, a CLI, a stable release, a runtime API, Control Plane access, simulation, hardware, and any physical or safety validation. The SDK documents that it makes no hard real-time or physical-safety guarantee.

## 3. Architecture traceability

| Element or boundary | Source | State | Demo consequence |
|---|---|---|---|
| SDK is a client-side, contract-first Python library above Skill and approved service APIs | `kritva-sdk` ARCHITECTURE.md (approved by the owner, D-150) | VERIFIED | The demo shows a library, not a service or runtime |
| First release has no network client | `kritva-sdk` ARCHITECTURE.md | VERIFIED | The demo makes no network call to a platform service |
| Upstream contract schemas are vendored as pinned immutable snapshots with a provenance record and a CI drift check | `kritva-sdk` ARCHITECTURE.md | VERIFIED | The demo can show the pinned versions and the drift check |
| Payload flow: version check, schema validation against the snapshot, typed model; upstream error codes are kept | `kritva-sdk` ARCHITECTURE.md | VERIFIED | The demo can show an unsupported version failing first |
| Package foundation and reproducible build (SDK-002) | `kritva-sdk` README, tasks list | VERIFIED as implemented; credit and acceptance are recorded in the register, not here | Build and clean-install steps can be shown |
| Typed errors, compatibility, minimal config, vendored Sense contract and validator (SDK-003) | `kritva-sdk` README | VERIFIED as implemented | Validator steps can be shown |
| Sense stream and frame-graph adapters with parity to the pinned upstream reference (SDK-005) | `kritva-sdk` README (D-161, D-181) | VERIFIED as implemented | Parity steps can be shown |
| SDK-001 architecture task | `kritva-sdk` README | VERIFIED | Architecture reference only |
| Sense contract pin for the SDK | DEP-006 (pin verified, D-201) | VERIFIED | The pin is `v0.2.0`. Vendored snapshot and CI drift check remain SDK conditions |
| Control Plane API and simulation interface | DEP-007, DEP-008 | UNRESOLVED | Excluded from this demo |
| Release and PyPI availability of the package name | `kritva-sdk` ARCHITECTURE.md open decisions | UNRESOLVED | No release or publish step is planned |
| Repo-level acceptance criteria for the SDK | `kritva-sdk` ACCEPTANCE_CRITERIA.md | PROPOSED | The demo does not claim repository acceptance |

## 4. Planned demo procedure

Steps for a presenter once the demo is owner-approved and the readiness review is complete:

1. Show the SDK repository and its architecture boundary (library, no client, vendored contracts).
2. Run the reproducible package build and the clean-environment install through the repository's own make targets.
3. Run the unit tests and the vendored-schema drift check.
4. Validate a Sense sample and show the typed model and the upstream error code on a bad payload.
5. Run the Sense conformance check against the pinned upstream reference.
6. State clearly what the SDK does not do (no network, no CLI, no release).

Exact commands come from `kritva-sdk` TESTING.md and its Makefile when the demo is approved. This plan does not restate them.

## 5. Dependencies

| Dependency | Provider | Source | State | Effect on readiness |
|---|---|---|---|---|
| Sense contract 0.1.0 and the pinned upstream reference | kritva-sense | DEP-006, `kritva-sdk` README | VERIFIED pin | Readiness review must still confirm the revision the SDK vendors |
| Upstream milestone V2-M1 | Program | register `upstream_milestones` | Context only | An unclosed upstream milestone blocks a READY claim (see register rules) |
| Schedule | `v2/planning/milestones.json` | D-183 | Not copied here | Date questions are answered there only |

## 6. Cross-program dependencies

None identified.

## 7. Evidence expected

CI evidence for the build, install, unit, drift and conformance runs at a named revision; the owner approval records for the mapped tasks; the readiness review record described in the register rules (integration check and demo-entry check with evidence and revision). Evidence is recorded in the register and decision records, not in this file.

## 8. Open questions and blockers

- V2-M1 closure conditions are open. Whether the formal demo date moves if V2-M1 does not close is an owner decision (D-184).
- The SDK milestone file in `kritva-sdk` may carry copied dates that differ from the program schedule. The program schedule governs.
- The Sense pin is verified (D-201). The readiness review must still confirm the revision the SDK vendors and that the CI drift check passes.

## 9. Approval

Decision that approves this plan: none yet.
