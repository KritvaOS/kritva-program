# kritva-program

> Program-level planning, governance and status reporting for the Kritva OS ecosystem: the decision log, the frozen baseline, approvals, release gates, risks, roadmap and the consolidated status view. This is a public repository.

| Property | Value |
|---|---|
| Project | KritvaOS |
| Repository | `KritvaOS/kritva-program` |
| Repository Type | Program governance |
| Visibility Class | PUBLIC |
| GitHub Setting | PUBLIC (verified 2026-10-25; D-072) |
| Lifecycle Status | ACTIVE |
| Repository Owner | Dinesh (owner) |
| Security Owner | Dinesh ([SECURITY.md](SECURITY.md), D-032) |
| Architecture | [v2/SYSTEM_ARCHITECTURE.md](v2/SYSTEM_ARCHITECTURE.md) and [v2/PLATFORM_ARCHITECTURE.md](v2/PLATFORM_ARCHITECTURE.md) (both retired by D-245 and kept as records: no program-level architecture is asserted) |
| Milestones | [v2/planning/V2_MILESTONE_PLAN.md](v2/planning/V2_MILESTONE_PLAN.md) (PROPOSED targets, not approved delivery commitments) |
| Tasks | [v2/tracking/baseline.json](v2/tracking/baseline.json) (baselined) and [v2/tracking/planning_inventory.json](v2/tracking/planning_inventory.json) (planning only) |
| Acceptance Criteria | Acceptance standard, APPROVED and controlling: authoritative copy [`common/acceptance/ACCEPTANCE_STANDARD.md`](https://github.com/KritvaOS/kritva-standard/blob/main/common/acceptance/ACCEPTANCE_STANDARD.md) in `KritvaOS/kritva-standard`; [v2/planning/ACCEPTANCE_STANDARD.md](v2/planning/ACCEPTANCE_STANDARD.md) is an old copy kept until cleanup |
| Status Reporting | [v2/tracking/STATUS_VIEW.md](v2/tracking/STATUS_VIEW.md) (generated snapshot) and [schema/status.schema.json](schema/status.schema.json) |
| License | [LICENSE](LICENSE) (Apache-2.0; D-074) |

This README follows the [Kritva README standard](https://github.com/KritvaOS/kritva-standard/blob/main/common/readme/README_STANDARD.md) (D-055). It is the entry point; the documents it links own the detail.

## 1. Purpose and Scope

This repository records program-level truth. It owns the plan, the frozen baseline, approvals, gates, risks, decisions, committed snapshots of each repository's status, and the consolidated progress view.

It does **not** contain engineering source code, and it is not the authority for any repository's implementation, tests or releases. Those stay in the engineering repositories, which report facts to this one. Dinesh (owner and Security Owner) decides; advice from AI tools is advisory only.

## 2. Program Governance

| Topic | Rule | Where |
|---|---|---|
| Decision authority | The owner decides. The log is append-only: add a row or update a row's status and consequences with evidence; never rewrite a decision's meaning | [v2/DECISIONS.md](v2/DECISIONS.md) |
| Agent rules | What an agent may and may not change; status semantics; validation before a PR | [AGENTS.md](AGENTS.md) |
| Approvals | A repository can never accept its own work. Approvals are an append-only ledger | [v2/tracking/approvals.json](v2/tracking/approvals.json) |
| Code ownership | Single code owner; a second reviewer is a program decision (D-025) | [.github/CODEOWNERS](.github/CODEOWNERS) |
| Pending owner input | Open decisions and reviews, generated from structured records | [PENDING_DECISIONS.md](v2/planning/PENDING_DECISIONS.md), [PENDING_REVIEWS.md](v2/planning/PENDING_REVIEWS.md) |


## 2A. Public Program Scope and Authority

This repository is the independent public program authority for the Kritva open-source ecosystem. It owns the public program decisions, repository planning sequence, baseline, approvals, gates, planning inventory and public status reporting for Core, Community and the public capability repositories registered here.

The private Enterprise program is a separate authority for the integrated product plan and Enterprise scope. This public repository is not generated from the private repository. Enterprise may consume public status and release evidence as read-only, commit-pinned inputs, but does not edit public decisions, baselines, approvals or gates (D-154; cross-reference ENT:ED-095).

The public baseline and task records remain unchanged by this authority clarification. Repository implementation evidence is reported by engineering repositories; acceptance and credit remain governed by this program's approved records.

## 3. KritvaOS Ecosystem Overview

The repositories of the program, for navigation. The roster, the dependency order, the approval roles and the required checks are owned by [repo-pipeline.json](v2/planning/repo-pipeline.json) (read by `scripts/pipeline/ship-prs.sh`), not by this table. Each repository states its own visibility in its README.

| Repository | Role |
|---|---|
| [kritva-program](https://github.com/KritvaOS/kritva-program) | This repository: plan, baseline, decisions, approvals, gates, source snapshots, consolidated reporting |
| [kritva-core](https://github.com/KritvaOS/kritva-core) | Kritva Core implementation and its engineering evidence (baselined) |
| [kritvaos-community](https://github.com/KritvaOS/kritvaos-community) | Community implementation, integration and evidence (baselined) |
| [kritva-motion](https://github.com/KritvaOS/kritva-motion), [kritva-sense](https://github.com/KritvaOS/kritva-sense), [kritva-mind](https://github.com/KritvaOS/kritva-mind), [kritva-skill](https://github.com/KritvaOS/kritva-skill) | Capability repositories: motion, perception, reasoning and skills (planning only; each runs the PR acceptance gate) |
| [kritva-sdk](https://github.com/KritvaOS/kritva-sdk) | Python SDK: contract-first typed models and validators over approved contracts, first for Sense 0.1.0 (planning only; no network client until an approved API exists) |
| [kritva-studio](https://github.com/KritvaOS/kritva-studio) | Studio developer workbench (planning only; no Studio code and no task approved) |
| [kritva-actuator](https://github.com/KritvaOS/kritva-actuator) | Parent actuator repository: shared interface, requirements and integration (planning only) |
| [kritva-actuator-embedded](https://github.com/KritvaOS/kritva-actuator-embedded) | Firmware and electronics for the actuator family (planning only; HOLD lifted by D-052) |
| [kritva-actuator-s](https://github.com/KritvaOS/kritva-actuator-s), [-m](https://github.com/KritvaOS/kritva-actuator-m), [-l](https://github.com/KritvaOS/kritva-actuator-l) | Mechanical design of the S, M and L variants (planning only; HOLD lifted by D-052) |

The generated view of that roster, with order, approval roles and required checks, is [V2_REPO_PLAN.md](v2/planning/V2_REPO_PLAN.md).

Two kinds of relationship are kept apart. An **implementation dependency** is one repository consuming another's code, artifact or interface. A **governance dependency** is a repository reporting status and evidence to this one under the program schema. A dependency that is not yet established is labelled PROPOSED or PLANNED in [DEPENDENCY_MAP](v2/DEPENDENCY_MAP.md).

## 4. Program Architecture

```text
  each repo: status/status.json (schema 2.0)       engineering repositories report facts
                    |
                    v
          sources/  (committed snapshots)           this repository stores copies, never edits them
                    |
                    v
   tools/consolidate_status.py  <---  baseline, approvals, gates     this repository owns credit
              |             |
              v             v
  consolidated_status.json   STATUS_VIEW.md (summary)   STATUS_DETAIL.md (full tables)
```

| Layer | Responsibility | Where |
|---|---|---|
| Program plan (DRAFT) | Goals, scope, phases, governance | [v2/PROGRAM_PLAN.md](v2/PROGRAM_PLAN.md) |
| System and platform architecture (retired, D-245) | Component names only; relationships and interfaces are not documented yet | [SYSTEM_ARCHITECTURE](v2/SYSTEM_ARCHITECTURE.md), [PLATFORM_ARCHITECTURE](v2/PLATFORM_ARCHITECTURE.md), [PRODUCT_SCOPE](v2/PRODUCT_SCOPE.md) |
| Baseline and approvals | Approved tasks, weights and acceptance records | [v2/tracking/](v2/tracking/) |
| Evidence | Committed snapshots of repository status | [sources/](sources/) |
| Status computation | Validation and consolidated progress | [tools/](tools/) |
| Status presentation | Generated snapshots of the inputs above; they can lag them | [STATUS_VIEW.md](v2/tracking/STATUS_VIEW.md), [STATUS_DETAIL.md](v2/tracking/STATUS_DETAIL.md) |

Engineering repositories report implementation facts. This repository owns baseline credit and approvals. A repository edit never creates credit.

## 5. Planning Model and Milestones

| Concept | What it is | Where it lives |
|---|---|---|
| Phases P0-P8 | Frozen sequence: FOUNDATION, STUDIO, BUILD & ARTIFACT, CONTROL PLANE, BOOKING & COMMERCIAL, EXECUTION, LAB & ROBOT, LIVE & RESULTS, PRODUCTION | [v2/PROGRAM_PLAN.md](v2/PROGRAM_PLAN.md), [v2/ROADMAP.md](v2/ROADMAP.md) |
| Workstreams | Registered areas of work, each owned by a repository where one exists | [v2/tracking/workstreams.json](v2/tracking/workstreams.json) |
| Baseline | The approved, frozen set of tasks and weights that progress is measured against | [v2/tracking/baseline.json](v2/tracking/baseline.json), [baselines/](v2/tracking/baselines/) |
| Planning inventory | Tasks planned but not baselined (actuators, capability repositories). Planning only: no weights, no credit | [v2/tracking/planning_inventory.json](v2/tracking/planning_inventory.json) |
| V2 milestone plan | Nine proposed phase milestones (V2-M0 to V2-M8) with per-repository milestones and proposed target dates. PROPOSED planning targets, not a committed delivery schedule; the start and horizon are owner answers recorded in D-044. A planning layer: no tasks, weights or credit, separate from the baseline | [v2/planning/V2_MILESTONE_PLAN.md](v2/planning/V2_MILESTONE_PLAN.md) |

Planning is not acceptance. Proposed milestones, newly drafted tasks, finished implementation and passing tests do not by themselves change the baseline or earn credit. Phase baseline dates are **not approved** ([ROADMAP](v2/ROADMAP.md)); the dates in the milestone plan are proposed targets and are not delivery commitments. Mechanical work is on HOLD (D-003); D-052 lifts it for the actuator workstreams, and the actuator local gates still apply.

## 6. Repository Structure and Responsibilities

| Path | Responsibility | Label | Edit by hand? |
|---|---|---|---|
| [README.md](README.md) | Entry point and navigation | REFERENCE | yes |
| [AGENTS.md](AGENTS.md) | Rules for agents working here | AUTHORITATIVE | owner decision |
| [SECURITY.md](SECURITY.md) | Vulnerability reporting and secrets policy | AUTHORITATIVE | owner decision |
| [Makefile](Makefile) | Program helpers: `pr_open`, `pr_watch`, `pr_land`, `sync`, `test`, `regen`, `verify`, `pr_check`, `ship`, `merge`, `readme_check` (`make help` lists them) | INPUT | yes, with tests |
| [v2/](v2/) | Program documents: plan, scope, roadmap, gates, risks, decisions, reviews | MIXED: each document has its own label (section 7) | per document |
| [v2/tracking/](v2/tracking/) | Baseline, approvals and gate closures (INPUT: the JSON files); the status view and `consolidated_status.json` (GENERATED) | MIXED: INPUT and GENERATED, per file | see section 17 |
| [v2/planning/](v2/planning/) | Repository pipeline, milestones and decision records (INPUT: the JSON files); V2_MILESTONE_PLAN, V2_REPO_PLAN, PENDING_* (GENERATED); ACCEPTANCE_STANDARD (old copy of the APPROVED standard, whose authoritative copy is in `KritvaOS/kritva-standard`) and a pointer to the README standard, which now lives in `KritvaOS/kritva-standard` (D-066) | MIXED: INPUT, GENERATED and AUTHORITATIVE, per file | see section 17 |
| [sources/](sources/) | Copies of each repository's `status/status.json`, provenance in `MANIFEST.json` | SNAPSHOT | no: refresh |
| [status/](status/) | This repository's own status report (workstream CI_DEV_INFRA) | INPUT | via its generator |
| [schema/](schema/) | `status.schema.json`, the status report schema (version 2.0) | AUTHORITATIVE | owner decision |
| [tools/](tools/) | Consolidator and planning helpers | INPUT | yes, with tests |
| [scripts/security/](scripts/security/) | Commit-message check used by CI; commit-format checker; conflict-marker, action-pin and personal-data checks (`personal_data_allowlist.json` lists accepted hits by hash, no values) | INPUT | yes, with tests |
| [scripts/pipeline/](scripts/pipeline/) | `ship-prs.sh`, `manifest.py`, `pr_gate.py` (report-only PR gate, D-045), `pr_check.py` (D-046) | INPUT | yes, with tests |
| [scripts/docs/](scripts/docs/) | `check_readme.py`, the README standard check | INPUT | yes, with tests |
| [scripts/supply_chain/](scripts/supply_chain/) | `supply_chain_audit.py`, the weekly supply-chain report over the public repositories, and the hash-pinned pip-audit install it uses | INPUT | yes, with tests |
| [scripts/template_drift/](scripts/template_drift/) | `check_template_drift.py`: each downstream copy of a shared tool equals its template here or declares a local variant ([tools/repo-templates/README.md](tools/repo-templates/README.md)) | INPUT | yes, with tests |
| [tests/](tests/) | Unit tests for the tools | EVIDENCE | extend with changes |
| [.github/](.github/) | Workflows (`commit-message-check`, `decision-ids`, `kept-documents`, `pr-acceptance-gate`, `readme-check`, `repo-names`, `secret-scan`, `source-freshness`, `status`, `supply-chain-audit`, `tag-policy-check`, `template-drift`, `unit-tests`), PR template, PR gate config `kritva-gate.json` and CODEOWNERS | AUTHORITATIVE | owner review |

## 7. Program-of-Record Documents

| Document | Label, status | What it answers |
|---|---|---|
| [v2/README.md](v2/README.md) | REFERENCE | Program dashboard and planning document index (not an alternative source of architecture) |
| [v2/PROGRAM_PLAN.md](v2/PROGRAM_PLAN.md) | AUTHORITATIVE, DRAFT | Scope, phases, operating model |
| [v2/ROADMAP.md](v2/ROADMAP.md) | RETIRED (D-245); kept as a record | Earlier phase order and forecast rules; the frozen phase names are in PROGRAM_PLAN.md |
| [v2/DECISIONS.md](v2/DECISIONS.md) | AUTHORITATIVE, append-only | What was decided and why (D-001 onward) |
| [v2/tracking/baseline.json](v2/tracking/baseline.json) | INPUT, frozen baseline | Approved tasks and weights |
| [v2/tracking/approvals.json](v2/tracking/approvals.json) | EVIDENCE, append-only | Review and acceptance records |
| [v2/tracking/deliverable_kinds.json](v2/tracking/deliverable_kinds.json) | INPUT (schema `schema/deliverable_kinds.schema.json`) | Deliverable kind of each baseline task (record, specification, software, integration, hardware; Owner decision Q-OD-03, 2a). Never read for credit, acceptance or readiness |
| [v2/GATE_REGISTER.md](v2/GATE_REGISTER.md) | RETIRED (D-245); kept as a record | Earlier phase gates, never approved |
| [v2/planning/ACCEPTANCE_STANDARD.md](v2/planning/ACCEPTANCE_STANDARD.md) | REFERENCE: old copy, not updated; the authoritative copy is in `KritvaOS/kritva-standard` | Definition of done, test gates, commit format, tags. The standard is APPROVED (PD-005 and PD-006 by D-080, PD-007 by D-047, PD-010 by D-053) and is the controlling engineering governance and acceptance document; the Engineering Contract stays DRAFT with no independent normative effect until the Owner approves it (Owner decision Q-OD-01, 2026-12-19). Section 4 (commit text) is enforced in every repository (D-053, D-061, D-070) |
| [v2/REPOSITORY_BASELINE.md](v2/REPOSITORY_BASELINE.md) | RETIRED (D-245); kept as a record | Unfilled reconciliation template |
| [v2/REQUIREMENT_TRACEABILITY.md](v2/REQUIREMENT_TRACEABILITY.md) | RETIRED (D-245); kept as a record | Unfilled requirement traceability |
| [v2/tracking/ONBOARDING.md](v2/tracking/ONBOARDING.md) | REFERENCE | How a repository starts reporting |

## 8. Workstream Dependencies and Critical Path

[v2/DEPENDENCY_MAP.md](v2/DEPENDENCY_MAP.md) lists provider and consumer relationships and [v2/CRITICAL_PATH.md](v2/CRITICAL_PATH.md) the chain that controls sequencing. The PR order of the repositories is in [V2_REPO_PLAN.md](v2/planning/V2_REPO_PLAN.md).

## 9. Status Reporting and Consolidation

1. **Repositories report facts.** Each repository's generator writes `status/status.json` (schema 2.0): per task, `execution`, `git_sync`, `readiness` and `evidence`. A report carries facts only: it never contains review, acceptance, approval or program credit. [v2/tracking/ONBOARDING.md](v2/tracking/ONBOARDING.md) describes how a repository joins.
2. **Snapshots.** `sources/` holds committed copies of each repository's status. They are refreshed by hand in this repository with `python3 tools/refresh_sources.py` and change only through a pull request that a human reviews and the owner merges (D-247, which replaces D-075). No workflow writes them; the weekly `source-freshness` check only reports their age (D-238).
3. **Consolidation.** `tools/consolidate_status.py` validates every report against the baseline and approvals and computes progress. Stale, missing or unverified inputs earn no credit and are never silently passed.
4. **Generated views.** [STATUS_VIEW.md](v2/tracking/STATUS_VIEW.md) is the short summary (owner actions and blockers, changes since the last snapshot, the measures, progress by workstream, readiness, dated milestones, data quality). [STATUS_DETAIL.md](v2/tracking/STATUS_DETAIL.md) holds the full tables.

A workstream's existence, or a task in the planning inventory, does not put it in the weighted baseline. Only tasks admitted through the baseline governance process (a decision and a baseline amendment) affect accepted progress.

Read the current numbers in the generated views. They are not copied here, and the views are derived snapshots: they can lag their inputs and they print their own warnings and freshness gaps.

## 10. Acceptance, Evidence and Approval

Four things are kept apart and never merged into one flag: **reported execution** (a repository says the work is done), **evidence** (commit and CI records, with their scope), **accepted progress** (an approval in the ledger) and **release readiness** (the gates). Code written, a commit, a merged PR, a passing local test or a status file saying PASS is not acceptance.

| Measure | Definition | Source |
|---|---|---|
| Accepted engineering progress | Accepted weight over baseline weight of the frozen baseline. Credit needs an approval and CI evidence under the program's evidence rule | baseline, approvals, status reports |

None of these is a delivery date and they are not averaged into a health figure. Before reading a task as verified, read its evidence scope and commit in [STATUS_DETAIL.md](v2/tracking/STATUS_DETAIL.md): some evidence is a milestone-level run on a later commit, not a run on the task's own commit.

## 11. Gates, Risks and Decisions

Open safety and release gates give zero credit to the tasks in their scope: [baseline.json](v2/tracking/baseline.json) and [gate_closures.json](v2/tracking/gate_closures.json). The phase gate register and the risk register are retired and kept as records (D-245). Decisions: [DECISIONS.md](v2/DECISIONS.md). Independent reviews: [v2/reviews/](v2/reviews/).

## 12. Toolchain and Development Workflow

| Tool | Purpose | Check |
|---|---|---|
| Python 3 (standard library only) | Tools, tests and pipeline scripts | `python3 --version` |
| GitHub CLI `gh`, signed in | `pr_open`, `pr_land`, `pr_check`, `ship`, `merge` | `gh auth status` |
| GNU make | Front end for the helpers | `make help` |

Change an input (baseline, approvals, gates, sources, planning inventory, v2/planning records), regenerate, and commit the generated files in the same pull request.

> **Privileged commands.** `make pr_check` submits an approving review as the signed-in `gh` user unless you add `DRY=1`. `make pr_land`, `make ship` and `make merge` merge pull requests with `--admin` and sync your local `main`. Run `DRY=1` first and check the repository and PR number. `generate` commands write files locally; `check` commands only read.

```bash
make help                                                            # list every command
make regen                                                           # generate: regenerate JSON, STATUS_VIEW.md and STATUS_DETAIL.md (the same as the python3 tools/consolidate_status.py --sources-dir sources line)
make verify                                                          # check: the committed status files match their inputs
make preflight                                                       # check: run the CI checks locally and list every failure (git fetch origin first)
make hooks-install                                                   # modify: make git push run make preflight in this clone (make preflight-hook-off turns it off)
make pr_open TAR=~/Downloads/x.tar.gz BRANCH=chore/x MSG="chore(x): ..."   # handoff tarball to PR: branch, extract, test, commit, push, open (DRY=1 to preview)
make pr_watch                                                        # wait for the PR's checks
make pr_land                                                         # merge the current branch's PR (--admin) after the checks pass, back to an updated main
make pr_check all DRY=1                                              # check: report only, no review is submitted
make pr_check all                                                    # sweep the REPOS list in the Makefile; approves the clear ones (DRY=1 to only report)
make pr_check REPO=kritva-sense PR=7                                 # one PR
make ship TAR=~/Downloads/x.tar.gz BRANCH=feat/x                     # ship a patch tarball: PR, checks, merge, sync (DRY=1 to preview)
make merge REPO=kritva-sense PR=7                                    # merge a PR you pushed yourself (checks, gate, --admin, sync)
```

`make ship` opens the PR, waits for the required checks and merges in one run. Use `make merge` only for a PR you opened by hand or one that `ship` left open.

## 13. Validation and Regression

| Check | Command | Runs in CI? |
|---|---|---|
| Unit tests | `python3 -m unittest discover -s tests` | yes (`status`) |
| Generated status is current | `python3 tools/consolidate_status.py --sources-dir sources --check` | yes (`status`) |
| Planning inventory rules | `python3 tools/check_planning_inventory.py .` | yes (`status`) |
| V2 planning records and generated views | `python3 tools/planning.py --check` (also covered by `consolidate_status --check`) | yes (`status`) |
| PR pipeline manifest | `python3 scripts/pipeline/manifest.py validate` | no, run locally |
| README standard | `make readme_check` (the workflow runs the checker's tests and the same check) | yes (`readme-check`; not a required check yet, D-067) |
| Commit text | `python3 scripts/security/check_commit_messages.py` and `check_commit_format.py` | yes (`commit-message-check`) |
| No merge-conflict markers in changed files | `make conflict-markers` (runs `scripts/security/check_conflict_markers.py`) | yes (`commit-message-check`) |
| No email address, international phone number, IPv4 address or home-folder path in changed files, outside reserved forms and the allow-list (reports file and line only; not a general personal-data or secret scan) | `make personal-data` (runs `scripts/security/check_personal_data.py`; `--all` checks every tracked file) | yes (`commit-message-check`) |
| Every workflow and template `uses:` pinned to a full commit SHA with a version comment | `python3 scripts/security/check_action_pins.py .github tools/ci-templates tools/repo-templates` | yes (`commit-message-check`) |
| Secrets | `secret-scan` workflow | yes |
| Known advisories and unpinned installs in the public repositories | `python3 scripts/supply_chain/supply_chain_audit.py` (needs pip-audit and npm) | yes (`supply-chain-audit`, weekly and manual; report only, not a required check) |
| Age of the committed copies in `sources/` against the manifest's stale limit, and whether each public repository has moved since | `python3 tools/check_source_freshness.py --remote` (reads anonymously, writes nothing) | yes (`source-freshness`, weekly and manual; report only, not a required check; refreshing stays manual with `tools/refresh_sources.py`) |
| Every decision ID cited in a tracked file has a row in `v2/DECISIONS.md` or is named in its withheld-IDs sentence; IDs cited only under `tests/` are test placeholders | `python3 tools/check_decision_ids.py` (reads tracked files, writes nothing) | yes (`decision-ids`, on pull requests and pushes to `main`; not a required check) |
| No kept document directly under `v2/` is a skeleton or a template or still has to-be-decided placeholders; retired documents (D-245, D-248) are skipped; the tool's list of known exceptions, reported but not failed, is empty since D-248 | `python3 tools/check_kept_documents.py` (reads files, writes nothing) | yes (`kept-documents`, on pull requests and pushes to `main`; not a required check) |
| Live references use the Enterprise repository's canonical name, `kritva-enterprise-program` (D-246); the decision log, decision data, reviews, `sources/` copies and tests keep the name they were written with | `python3 tools/check_repo_names.py` (reads tracked files, writes nothing) | yes (`repo-names`, on pull requests and pushes to `main`; not a required check) |
| Downstream copies of shared tools match their templates | `python3 scripts/template_drift/check_template_drift.py` | yes (`template-drift`, on template changes, weekly and manual; known drift is reported, new drift fails; not a required check) |

Regression tests live in [tests/](tests/); a defect fixed in a tool gets a test there. This repository has no hardware, so there is no hardware validation. A check that is not run in CI is listed as such.

## 14. Git Workflow and Change Control

- Changes go through a pull request. Required checks and approval roles are in [V2_REPO_PLAN.md](v2/planning/V2_REPO_PLAN.md).
- **Commit text** (adopted and enforced in this repository, D-053; every other repository adopted it under D-061 and D-070 (PD-019 is closed); section 4 of the APPROVED acceptance standard, authoritative copy in `KritvaOS/kritva-standard`; old copy [ACCEPTANCE_STANDARD](v2/planning/ACCEPTANCE_STANDARD.md)): header `type(scope): summary [optional TASK-ID]` of at most 90 characters; types feat, fix, docs, refactor, test, build, ci, chore, perf, revert, security; then one footer line `Task: ID` or `Tasks: ID, ID`; `Tasks: None (reason)` only on docs or chore commits. AI session trailers and claude.ai session links are rejected.
- **Merge method:** merge commit (D-053).
- **Releases:** annotated SemVer tags created only after the approved merge. A tag is evidence, not milestone closure.
- **PR text:** [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md).
- Never edit `baseline.json`, `approvals.json`, `gate_closures.json` or the generated status files by hand. See [AGENTS.md](AGENTS.md) and [SECURITY.md](SECURITY.md).

## 15. Security and Safety

- Vulnerabilities: Report as described in [SECURITY.md](SECURITY.md): GitHub private vulnerability reporting first, with a direct-contact fallback. The Security Owner reports having tested the route on 18 October 2026 (D-068); that is ATTESTED, not independently verified. Never put details of an unfixed vulnerability in a public issue, pull request or commit message.
- Secrets: never commit credentials, tokens, private keys or production data, public or private. The `secret-scan` workflow runs on every PR.
- This repository holds no hardware and runs no actuators. Safety is tracked here as gates: an open safety gate gives zero credit to its tasks (section 11), and software tests or simulation never close a physical safety gate. Mechanical HOLD (D-003) and its lift for the actuator workstreams (D-052) are decisions in the log.

## 16. Release and Versioning

This repository is not released as a product. Program baselines are frozen versions under [v2/tracking/baselines/](v2/tracking/baselines/), recorded by decision. Engineering repositories release with annotated SemVer tags created after the approved merge (D-044); a tag is evidence, not milestone closure. Compatibility between repositories is tracked in [DEPENDENCY_MAP](v2/DEPENDENCY_MAP.md).

## 17. Generated Reports and Data Integrity

| File | Label | Generated by | Change it by |
|---|---|---|---|
| [consolidated_status.json](v2/tracking/consolidated_status.json), [STATUS_VIEW.md](v2/tracking/STATUS_VIEW.md), [STATUS_DETAIL.md](v2/tracking/STATUS_DETAIL.md) | GENERATED | `tools/consolidate_status.py` | editing the inputs, then regenerating |
| [V2_MILESTONE_PLAN.md](v2/planning/V2_MILESTONE_PLAN.md), [V2_REPO_PLAN.md](v2/planning/V2_REPO_PLAN.md), [PENDING_DECISIONS.md](v2/planning/PENDING_DECISIONS.md), [PENDING_REVIEWS.md](v2/planning/PENDING_REVIEWS.md) | GENERATED | `tools/planning.py` from `v2/planning/*.json` | editing the JSON, then regenerating |
| [sources/](sources/) | SNAPSHOT | `tools/refresh_sources.py`, run by hand (D-247) | an owner-merged pull request with the refreshed copies |

Editing a generated view is not changing the baseline, and editing a snapshot is not new evidence from the engineering repository.

## 18. Related Repositories

See section 3 for the list and [DEPENDENCY_MAP](v2/DEPENDENCY_MAP.md) for the relationships. Each engineering repository's README links its own architecture, milestones, tasks and acceptance documents, and follows the same [README standard](https://github.com/KritvaOS/kritva-standard/blob/main/common/readme/README_STANDARD.md). The rollout order is in [README_MIGRATION_PLAN.md](https://github.com/KritvaOS/kritva-standard/blob/main/common/readme/README_MIGRATION_PLAN.md).

## 19. Document Index

- Start here: [v2/README.md](v2/README.md) (dashboard and document index), [STATUS_VIEW.md](v2/tracking/STATUS_VIEW.md) (generated summary), [DECISIONS.md](v2/DECISIONS.md).
- Plans: [PROGRAM_PLAN](v2/PROGRAM_PLAN.md), [ROADMAP](v2/ROADMAP.md), [V2_MILESTONE_PLAN](v2/planning/V2_MILESTONE_PLAN.md), [V2_REPO_PLAN](v2/planning/V2_REPO_PLAN.md).
- Rules: [ACCEPTANCE_STANDARD](v2/planning/ACCEPTANCE_STANDARD.md), [AGENTS](AGENTS.md), [SECURITY](SECURITY.md).
- README rollout standards (one package, in `KritvaOS/kritva-standard` from 2026-11-15): [README_STANDARD](https://github.com/KritvaOS/kritva-standard/blob/main/common/readme/README_STANDARD.md), [README_TEMPLATE_PUBLIC](https://github.com/KritvaOS/kritva-standard/blob/main/common/readme/README_TEMPLATE_PUBLIC.md), [README_TEMPLATE_PRIVATE](https://github.com/KritvaOS/kritva-standard/blob/main/common/readme/README_TEMPLATE_PRIVATE.md), [DOCUMENT_HEADER_STANDARD](https://github.com/KritvaOS/kritva-standard/blob/main/common/readme/DOCUMENT_HEADER_STANDARD.md), [README_REVIEW_CHECKLIST](https://github.com/KritvaOS/kritva-standard/blob/main/common/readme/README_REVIEW_CHECKLIST.md), [README_MIGRATION_PLAN](https://github.com/KritvaOS/kritva-standard/blob/main/common/readme/README_MIGRATION_PLAN.md).
- Other templates: [PR template](v2/planning/templates/PULL_REQUEST_TEMPLATE.md), [acceptance criteria](v2/planning/templates/ACCEPTANCE_CRITERIA.template.md), [completion record](v2/planning/templates/COMPLETION_RECORD.template.md).

## 20. License

Licensed under the Apache License, Version 2.0. Copyright (c) 2026 Kritva Robotics Private Limited. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
