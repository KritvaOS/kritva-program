# KritvaOS Architecture Gap Closure Proposal v1.1

- **Status:** Items 1 to 9 of section 16 approved as owner direction (D-228, interim D-047, not independent review); items 10 and 11 open
- **Date:** 2026-12-13
- **Source:** Claude Doc "KritvaOS Architecture Gap Closure Proposal v1.1" (rev 39), exported to Markdown; reviewed with ChatGPT, advisory only
- **Applies to:** kritva-program and the capability repositories it plans; this file approves no contract, task, baseline, weight, credit or gate

## Status and authority

Version 1.1. It reconciles the architecture gaps raised by Gemini (KRITVA-AUD-20261213-001) with the contracts and decisions that already exist. It is not a new architecture authority, interface contract, decision, baseline or task authorization.

- **Authority:** existing contracts stay normative for their own interfaces, and kritva-program `v2/DECISIONS.md` stays the central decision log. Where this proposal and a contract differ, the contract wins until a decision changes it.
- **Approval:** any approval of this proposal is owner direction under interim D-047. It is not independent review and changes no task credit, weight, baseline or gate.
- **Scope:** software architecture only. Physical, hardware-in-the-loop and safety validation stay held (V2-M6 HOLD, DEP-004, PD-002). Software-only engineering work (architecture, interfaces, adapters, validators, mocked tests) is permitted under the D-003 mechanical HOLD by D-223; design execution and physical realisation stay under D-003.
- **Prepared by:** Claude, after a review aligned with ChatGPT on 2026-12-13. Repository facts were read from local clones (section 2).

### Changes from v1

| Item | Change |
| --- | --- |
| C1 | Evidence base widened to the normative contracts; section 5 is now a delta against Motion, Skill and Mind contracts, not a new command envelope |
| C2 | The candidate safety states are removed; existing state models are kept separate |
| C3 | HAL placement becomes options for a decision record |
| C4 | Security (AG-10) raised to P0 as a blocker of authorization-dependent work, with no owner assumed |
| C5 | Hardware-in-the-loop and physical items are marked held |
| C6 | The new maturity and evidence vocabularies are replaced by a mapping to existing terms |
| C7 | Two gaps added: stale repository architecture doc, website architecture links |
| C8 | Diagrams derive from the cross-capability architecture |
| C9 | Source snapshot recorded; the stray web citation is removed |
| C10 | Numbering restarts in each section |

## Executive proposal

Kritva should close the Gemini gaps by consolidating, testing and linking contracts it already has, then filling the few gaps that are real. It should not adopt a middleware stack or write new design documents for their own sake.

Gemini's report was built from public web indexing only. It records kritvaos-community as "Not Indexed / Private", so its FAIL ratings say what a search engine found, not what the repositories contain. Checked against the repositories:

| Gemini finding | Repository position |
| --- | --- |
| Layer separation (PASS) | Agreed |
| HAL ownership (WARNING) | A real open decision: placement is not settled across repositories (section 4) |
| Real-time determinism (FAIL) | Partly valid: Core makes no real-time guarantee and no per-workload timing budget exists |
| IPC and data plane (FAIL) | Partly valid: the Nexus/Edge protocol exists; no high-bandwidth sensor data-plane contract exists |
| Fault and safety isolation (FAIL) | Not supported as stated: watchdog, heartbeat, fault and stop semantics are specified; one end-to-end safety view and its tests are missing |
| Public verifiability (FAIL) | The website's architecture links do not lead to the public GitHub documents; a cheap, real fix |
| 500 Hz to 1 kHz loop, iceoryx2 + Zenoh + DMA-BUF ADRs, 7.5/10 score | Not adopted |

The real gaps, in order:

1. A trusted platform security boundary (identity, role, permission). Motion and Skill both depend on it and it has no owner or task.
2. A decision on where hardware abstraction and drivers live.
3. Per-workload timing profiles, then transport-independent IPC classes.
4. One end-to-end safety view across Skill, Motion, Edge and endpoints, built from existing semantics, with tests.
5. Stale and missing public documentation: the repository architecture document and the website links.

Recommended first gate: the owner approves the principles (section 3) and the directions (section 16) as one decision record. HAL placement and security ownership are decided separately. No technology, operating system or control frequency is approved.

## Evidence base and source snapshot

Every repository fact in this proposal comes from the documents below, read from local clones on 2026-12-13. They are a targeted set, not an audit of every file. Before any baselining, record the exact branch and commit of each repository.

| Repository | Document | Status it declares | What it settles for this proposal |
| --- | --- | --- | --- |
| kritva-motion | `contract/MOTION_CONTRACT.md` | DRAFT revision 6, v0.1.0 preview tag (D-190); section 16 PROVISIONAL; sole normative source for Motion interfaces | Command fields, units, deadlines, clocks, feedback freshness, termination, joint state, faults, reserved and excluded scope |
| kritva-motion | `README.md` | Software evidence only | KOS-MOTION-003 lifecycle engine (accepted 2026-11-09); KOS-MOTION-004 backend interface and scripted S1 simulator (accepted 2026-11-15); KOS-MOTION-005 in-memory stores (in progress); no device I/O; actuator hardware, firmware and transport not owned |
| kritva-skill | `contract/SKILL_CONTRACT.md` | 0.1.1-draft, PROPOSED; task KOS-SKILL-001 accepted under D-226 (criteria v2, D-225); contract not approved or released | Mind proposal intake (4), authorization (5), preconditions (6), Motion mapping (7.2 PROVISIONAL), cancellation and safety boundary (7.4); security-dependent parts not normative until a platform security boundary is approved; joint-review findings of #48 and #76 dispositioned (12 applied, 3 no change, 1 deferred, 2 upstream Mind items) |
| kritva-mind | `contract/SEMANTICS.md` | 0.1.0-draft, PROPOSED | Request cancellation; Mind does not authenticate callers (decision C-5); proposals of PARTIAL, FAILED and CANCELLED results are not executed |
| kritva-sense | `contract/SENSE_CONTRACT.md` | 0.1.0 APPROVED (owner, interim D-047; central approval A076) | Sample contract; excludes transport, device drivers, calibration and inference |
| kritva-sense | `README.md` | KOS-SENSE-001 to 010 accepted, synthetic data only | Validator, frame graph, stream contract, conformance harness; no sensor driver |
| kritva-sim | `README.md` | Contracts only (D-206) | No simulator backend; software and simulation only (DEP-004); V2-M6 HOLD |
| kritvaos-community | `docs/architecture/CROSS_CAPABILITY_ARCHITECTURE.md` | DRAFT revision 2; program snapshot `9cefb647` (decisions through D-217); task accepted as a 2026-12-08 snapshot under D-218, which approves no capability contract | Component placement, maturity vocabulary, dependency direction, cross-capability rules, open interfaces |
| kritvaos-community | `docs/architecture/hardware/DRIVER_SAFETY_CONTRACT.md`, `DEVICE_ENDPOINT_ARCHITECTURE.md`, `KOS-I4_PROTOCOL.md` | Notes and protocol; KOS-I3/I4 closures C014/C015 cover the software contract only | Endpoint lifecycle, safe state, heartbeat timeout and ceiling, lost fault events, integrator duties |
| kritvaos-community | `docs/architecture/REPOSITORY_ARCHITECTURE.md` | No status declared | Stale: still recommends a monorepo (section 4) and lists a `docs/adr/` folder that does not exist (section 33) |
| kritva-core | `ARCHITECTURE.md` | Core library 1.0.0 | Platform contracts only, no drivers, no real-time guarantee, no Core-owned threads; `IWatchdog`; lifecycle table |
| kritva-program | `v2/planning/PENDING_DECISIONS.md` | Generated | PD-002 (reopening criteria for lab and robot work) PROPOSED, blocking V2-M6, owner UNASSIGNED |

### Program head

Settled after a fresh pull on 2026-12-13: local main, origin/main and FETCH\_HEAD are all at 28d06a5e3b133e08eaf4883e55c1345c12f713af, matching the head ChatGPT read on GitHub. The decision log runs to D-227.

## Architecture principles

Nine principles are proposed for owner approval. Eight restate rules that existing contracts already apply, so approving them aligns the program. AP-05 is new: a proposed cross-program requirement.

| ID | Principle | Already stated in |
| --- | --- | --- |
| AP-01 | A component consumes another only through a versioned, declared contract, never through internals | Sense contract (imports nothing from Mind, Skill or Motion); Motion and Skill dependency rules |
| AP-02 | Core is a foundation, not a driver repository: no device drivers, robot algorithms, cloud services or real-time guarantee by default | Core `ARCHITECTURE.md` sections 3 and 5 |
| AP-03 | Mind proposes; Skill authorizes and orchestrates; Motion validates and executes within its configured limits. Mind has no actuator authority | Cross-capability section 6; Skill section 4; Mind `SEMANTICS.md` |
| AP-04 | Safety enforcement does not depend on Mind or Skill being available or correct. Emergency stop is independent of Skill | Skill 7.4; Motion 2.2 and 2.4; driver safety contract |
| AP-05 | Timing requirements are set per workload and platform; there is no universal control frequency | New; Core section 7 requires real-time APIs to document their behaviour |
| AP-06 | Semantics, timing, ownership, buffer lifetime and failure behaviour are defined before any transport, IDL, scheduler or operating system is chosen | Motion section 19 item 5 (contract is transport-independent) |
| AP-07 | Simulation evidence is not physical evidence; `SIMULATION_ONLY` stays mandatory | Sim README; Motion 2.2; Sense README |
| AP-08 | Interoperate with existing ecosystems such as ROS 2 through optional adapters; none is a mandatory internal dependency | Core section 5 (no ROS 2 or DDS dependency) |
| AP-09 | Maturity is evidence-based: a diagram or proposal is not implementation, and owner approval under D-047 is not independent review | Cross-capability section 2; Motion section 19 item 3 |

## Responsibility model and HAL placement

Responsibilities are taken from each component's own contract or README, so the table records what is stated today. Rows marked PROPOSED are directions for owner approval.

| Component | Owns (as stated) | Does not own (as stated) |
| --- | --- | --- |
| Core | Component identity and metadata (not trusted principal identity), lifecycle, status, health, errors, results, events, configuration, time; platform service contracts (scheduler, clock, timer, watchdog) | Drivers, OS or RTOS interfaces, ROS 2/DDS, EtherCAT, authentication or authorization, real-time guarantee |
| Sense | Sample, frame-graph and stream contracts; reference validator | Transport, device drivers below the contract, calibration, inference, motion |
| Mind | Request, context and result contracts; proposals | Authentication of callers, actuator commands |
| Skill | Manifests, release resolution, authorization checks, preconditions, orchestration, cancellation | Identity issuance, authentication infrastructure, role administration, emergency stop |
| Motion | Meaning, validation, execution tracking and termination of motion requests; Execution Backend Interface | Motor control, actuator transport, firmware, sensor acquisition, skill orchestration, physical safety validation |
| Sim | Scenario and replay records, artifact interface | Simulator backend (not selected), physical or safety validation |
| SDK | Developer-facing Python client over approved contracts | Redefining upstream schemas |
| Community | System architecture; KOS-I3 hardware abstraction and device endpoints; KOS-I4 Nexus/Edge protocol | Capability contracts of other repositories |

### HAL placement is an open decision

No repository claims device drivers today. Core holds platform contracts only. Sense and Motion both exclude drivers. Motion assigns actuator hardware, firmware and transport to the kritva-actuator family, which is on HOLD. The common hardware abstraction and endpoint lifecycle are in Community (KOS-I3), and closures C014/C015 cover that software contract.

The repository architecture document adds two more statements: Motion "should consume hardware abstractions", and a separate `drivers/` area holds drivers. Placing drivers in Sense or Motion would contradict their contracts, so it is not offered as an option.

| Option | Common abstraction and endpoint lifecycle | Concrete drivers | Consequences |
| --- | --- | --- | --- |
| A. Keep current placement | Community (KOS-I3) | Device-family repositories (actuators: kritva-actuator family; sensors: producers outside Sense) | No change to C014/C015 evidence; Core stays minimal; Community carries a platform role beside its system role |
| B. Move the abstraction to Core | Core, as platform contracts | Device-family repositories | Core scope and its audit change; KOS-I3 code moves or is re-pinned; C014/C015 evidence must be re-established on the new location |
| C. Dedicated HAL repository | New repository | Device-family repositories | Needs a repo-pipeline decision; clearest ownership; more cross-repository pins |

The choice goes to its own kritva-program decision record, made by the owner with the Core, Community, Sense and Motion maintainers. This proposal recommends none of the three.

## Authority and safety: delta against existing contracts

Most of what v1 proposed as a future command envelope is already specified in Motion contract revision 6. The work is to close six named gaps and agree the Skill-to-Motion mapping, through the open joint reviews [kritva-motion#76](https://github.com/KritvaOS/kritva-motion/issues/76) and [kritva-mind#48](https://github.com/KritvaOS/kritva-mind/issues/48). No new envelope is drafted. Skill contract 0.1.1-draft has already dispositioned the joint-review findings (D-226). What remains is the Motion side of #76, one deferred item, and two upstream Mind items: \`SEMANTICS.md\` section 4 wording and matching version fixtures.

### Envelope requirements already covered

| v1 requirement | Where it is specified | State |
| --- | --- | --- |
| Unique command and request identifiers | Motion 5 (`command_id`), 7.4 (`client_request_id`, idempotency scoped to the authenticated client) | DRAFT |
| Contract version | Motion 1 | DRAFT |
| Target scope | Motion 4: single joint only; `joint_group`, `end_effector` and `robot` are reserved (18) | DRAFT |
| Command type, typed parameters, units | Motion 5 and 5.3 (every physical parameter declares its unit; no conversion) | DRAFT |
| Coordinate and reference frame | Not applicable in v0.1.0: commands are joint-space; Cartesian targets are reserved. Frames exist on the Sense side (frame graph) | Out of scope until a MINOR adds them |
| Timestamps and clock domain | Motion 10.1 and 10.2; Sense 4 and 6.1 | DRAFT / APPROVED |
| Deadline and expiry | Motion 10.3 (`deadline_ms`, latest start) and 10.4 (execution timeout) | DRAFT |
| Ordering | Motion 14.3 (event sequence numbers); Skill 7.3 (one Motion command at a time per run) | DRAFT / PROPOSED |
| Preconditions | Motion 8 (admission order); Skill 6 | DRAFT / PROVISIONAL (Skill 6.1) |
| Cancellation and stop | Motion 6, 10.5, 10.6 (a cancel is not a stop; unconfirmed termination sets `UNKNOWN`); Skill 7.1 and 7.4; Mind cancellation applies to Mind requests only | DRAFT / PROPOSED |
| Result and fault outcome | Motion 7 and 13 | DRAFT |
| Provenance | Motion 16.4 (originating client kept); Skill 8 and 8.2 (Mind result digest) | PROVISIONAL mapping (#76, #48) |

### Gaps to close

1. **Identity and authorization.** Motion 16 is PROVISIONAL until a Core security interface is pinned, and Skill's security-dependent parts are not normative until a platform boundary is approved. Neither exists. This is AG-10, now P0 (section 10). Gaps 2 to 6 and the mapping work do not wait for it; only the authorization-dependent parts do.
2. **Client liveness.** If Skill stops mid-command, the command runs until its execution timeout. No lease or client heartbeat exists between Skill and Motion; the KOS-I4 heartbeat covers Nexus to Edge only. Decide on #76 whether the execution timeout is sufficient or a lease is needed.
3. **Restart during an active command.** Motion's stores are in-memory (KOS-MOTION-005). What a Motion restart means for an active joint is not specified.
4. **Overload.** No contract states behaviour under resource exhaustion on the execution path. This joins the timing profiles (section 6).
5. **Emergency stop interface.** Skill 7.4 makes E-stop independent of Skill, and Motion 2.2 says STOP, HOLD and CANCEL are not E-stop. No E-stop signal or interface is defined anywhere. The software-facing signal can be specified now; anything physical stays held under V2-M6.
6. **Valid-from.** Motion defines a latest start but no earliest start. Record whether one is needed; if not, close the item.

### State models stay separate

Seven state models exist, and each describes a different thing. An end-to-end safety view maps between them and never merges them into one machine.

| Model | Describes | Notes |
| --- | --- | --- |
| Core component lifecycle | A runtime component | FAULT is left only through `shutdown()` |
| Core generic Lifecycle table | Allowed transitions | Lists FAULT → RECOVERING → READY, which no Component operation produces |
| Community endpoint lifecycle | A device endpoint | FAULT is left only through `shutdown()`; `on_fault()` reaches the safe state first |
| Motion command lifecycle | One command | `FAILED` is a command outcome |
| Motion joint state | What can be established about a joint | `control_state` (IDLE, ACTIVE, HOLDING, UNKNOWN) × `health_state` (READY, DEGRADED, FAULTED); must not be merged with command state (Motion 13.1) |
| Skill run lifecycle | One Skill run | Skill 7.1 |
| Mind result status | One Mind result | COMPLETED, PARTIAL, FAILED, CANCELLED |

## Real-time timing profiles

The program needs a timing-profile template, filled per workload and platform; it does not need a universal control frequency. Core makes no real-time guarantee and creates no threads, and the Python components (SDK, Mind, Skill, Motion reference code) are never presented as real-time execution.

Existing timing semantics to build on: Motion deadlines and timeouts on its monotonic clock (10.1 to 10.5), `max_feedback_age_ms` and feedback states (11.3), the finite `termination_confirm_timeout_ms` (10.5), the KOS-I4 heartbeat timeout and its integrator-set ceiling, and the integrator's `poll()` loop duty in the driver safety contract.

| Path | Properties to specify |
| --- | --- |
| Sensor acquisition | Sample period, timestamp accuracy, jitter, drop policy, maximum delivery age |
| Sensor-to-consumer data path | End-to-end latency, throughput, queue depth, backpressure |
| Actuator control (below Motion) | Control period, worst-case execution time, deadline-miss policy, priority, memory behaviour |
| Motion admission and termination | Admission latency, termination-confirmation bound, feedback age |
| Mind inference | Latency distribution, timeout, cancellation, partial-result policy |
| Skill orchestration | Dispatch overhead, deadline propagation, recovery |
| Nexus/Edge and distributed links | Clock quality, network delay and loss, partition behaviour, heartbeat ceiling |

Every profile states: target hardware and software; clock domain; period or trigger; worst-case execution time or justified bound; latency and jitter budgets; deadline-miss behaviour; priority and preemption assumptions; allocation and locking assumptions; CPU, accelerator, memory and bandwidth budgets; overload policy; startup, shutdown and restart behaviour; and the measurement method with sample count, percentile and worst value.

The choice of Linux with PREEMPT\_RT, an RTOS, MCU firmware or another scheduler is a platform decision, made after a profile exists. Profiles for physical actuator control need target hardware and stay held with V2-M6.

## IPC, data plane and serialization

Three communication classes are defined first, by their semantics. Technologies are benchmarked against them afterwards, and none is selected here.

| Class | Examples | Contract concerns | Existing contract |
| --- | --- | --- | --- |
| Control plane | Commands, acknowledgements, lifecycle, health, configuration | Reliability, ordering, bounded size, authentication, deadlines | Motion contract (transport-independent; library vs message form open, Motion 19 item 5) |
| Data plane | Camera frames, depth, point clouds, IMU streams, tensors | Throughput, buffer ownership and lifetime, copy eligibility, timestamps, backpressure | Sense sample and stream contracts (semantics only; transport excluded) |
| Distributed plane | Nexus to Edge, multi-compute, remote services | Discovery, partitions, QoS, security, clock quality, reconnection | KOS-I4 protocol and transport (Nexus/Edge) |

The gap is the data-plane transport for high-bandwidth streams: Sense defines what a sample means but not how large frames move between processes.

Candidates for later benchmarks include iceoryx2, Zenoh, ROS 2/DDS, shared memory, DMA-BUF, FlatBuffers, Cap'n Proto and Protocol Buffers. Three clarifications apply:

- DMA-BUF is a Linux buffer-sharing mechanism, not a cross-platform data-plane architecture.
- DLPack is a tensor interchange interface, not a memory-isolation or safety mechanism.
- Zero-copy is not a goal in itself: ownership, lifetime, coherency, isolation, portability and failure handling can outweigh copy avoidance.

Benchmarks measure, on target hardware and representative workloads: latency and jitter, sustained and burst throughput, CPU and context-switch cost, memory footprint, copy count, portability (Linux, RTOS, MCU, accelerators), backpressure and recovery, security and isolation, and operational cost and licensing. A technology may be chosen per class.

## ROS 2 interoperability

ROS 2 is supported through optional adapters, and Kritva-native contracts stay authoritative for Kritva interfaces. Core already excludes any ROS 2 or DDS interface from its production sources, and its repository audit enforces it.

1. Map semantics explicitly; similarly named fields or messages are not assumed to match. Motion's joint-space commands, deadlines and confirmation rules have no exact ROS 2 equivalent.
2. Keep ROS 2 dependencies out of Core and the base SDK package unless a decision adds them.
3. Publish supported distributions, QoS mapping, time and frame conventions only after a support matrix is approved.
4. Bridge conformance tests cover conversion, ordering, timestamps, cancellation, errors, and loss and reconnect.

The first deliverable is an interoperability requirements note and a proof-of-concept plan. It does not commit to a distribution or DDS vendor.

## Simulation-to-real evidence

The existing simulation work stays as it is: Sim owns scenario/replay records and the artifact interface (D-206), selects no backend, and labels all evidence `SIMULATION_ONLY`. Motion's scripted S1 simulator and Sense's synthetic generator are inputs that Sim reuses, not hardware evidence.

No new vocabulary is added. Proposal terms map onto existing ones as follows:

| Proposal term | Existing term to use |
| --- | --- |
| Documented, proposed | PROPOSED; DRAFT (cross-capability section 2) |
| Preview-tagged draft | DRAFT, PREVIEW-TAGGED |
| Repository accepted | Task ACCEPTED in the repository's `planning/TASKS.md` |
| Centrally accepted | Central approval record in kritva-program (A-nnn); contract APPROVED |
| Unit test, static analysis (no simulated plant) | Software evidence (the term Motion and Sense READMEs use) |
| Simulation, including software-in-the-loop | `SIMULATION_ONLY` |
| Hardware-in-the-loop, physical robot test | No term yet; defined only when V2-M6 reopens under PD-002 |

A later validation contract, created only after the V2-M6 hold is lifted, would record: robot and configuration identity; simulator and version; physics and model provenance; sensor and actuator model assumptions; clock semantics; seeds and replay limits; scenario and artifact digests; known model discrepancy; hardware and firmware identity; and sign-off authority per stage. A simulation artifact is never relabelled as hardware evidence.

## Cross-cutting requirements

### Security and trust boundary (P0)

The platform has no identity, role or permission boundary, and three capability contracts depend on it:

- Motion 16 (authentication and authorization) is PROVISIONAL: every submission must carry an identity assertion in the approved Core security format, which does not exist. Open item 1.
- Skill 5.1 and 6.1 are PROVISIONAL, and Skill states that its security-dependent parts cannot be normative until a trusted platform security boundary is approved.
- Mind does not authenticate callers (decision C-5) and relies on the platform boundary.
- Core states that it does not authenticate entities and provides no authorization boundary.

The owner of this boundary is not assumed. Core, a platform repository and the Control Plane API are all possible homes; the choice is a decision record. Requirements to cover: principal representation, authentication assurance, permission identifiers and scope grammar, freshness and revocation, failure behaviour, audit, process isolation, secrets, update integrity and network trust zones.

### Schema and version compatibility

One policy for schema identity, versioning, deprecation, provenance, consumer pinning and CI drift checks, applied by each contract owner. It does not create one schema repository. Sense, Motion and Skill already state MAJOR/MINOR rules; the policy aligns them. It starts from the capability contract inventory and compatibility matrix of PROPOSED-NEW-COMMUNITY-018-01, whose execution D-227 authorized (criteria still PROPOSED).

### Observability, deployment, compute and extensibility (P2)

- Observability: correlation identifiers, structured events, named clocks, metrics, health and fault context, with no telemetry vendor named. Motion 14 events and Core events are the starting point.
- Deployment and lifecycle: provisioning, discovery, version pinning, rollback, update integrity and offline operation, following existing Control Plane decisions (D-205).
- Heterogeneous compute: capability and resource contracts for CPU, GPU, NPU, memory, bandwidth, power and thermal limits across Nexus, Edge, Subnode and Endpoint.
- Extensibility: identity, version, lifecycle, capability declaration and security policy for adapters, Skills, Mind providers, simulator backends and SDK plugins.

## Architecture views

Community stays the system architecture entry point and kritva-program stays the decision authority. Views are derived from the cross-capability architecture (revision 2, accepted as a 2026-12-08 snapshot under D-218; it approves no capability contract) and cite its snapshot; they are not drawn fresh.

| ID | View | Source to derive from |
| --- | --- | --- |
| KOS-ARCH-C1 | System context: applications, SDK, KritvaOS, platform, robot, external ecosystems | Community `ARCHITECTURE.md` |
| KOS-ARCH-C2 | Components: seven capability components, Studio and Control Plane, Nexus/Edge hierarchy | Cross-capability section 3 |
| KOS-ARCH-C3 | Responsibility and dependency direction | Cross-capability section 5 (existing text diagram) |
| KOS-ARCH-CONTROL-01 | Mind → Skill → Motion authority, cancellation and feedback | Cross-capability sections 5 and 6; Motion 6, 7, 10 |
| KOS-ARCH-SAFETY-01 | Stop and safe-state paths across Skill, Motion, Edge and endpoint, mapped between the seven state models; each protection marked specified, implemented or integrator responsibility, and nothing shown as physically validated | Section 5 of this proposal; driver safety contract |
| KOS-ARCH-DATA-01 | Sensor sample path: producer, buffer, consumer, timestamps | Sense contracts |
| KOS-ARCH-DEPLOY-01 | Nexus, Edge, Subnode, Endpoint and optional remote nodes | Community repository and device endpoint architecture |
| KOS-ARCH-SIM-01 | Scenario, replay and artifact flow, labelled `SIMULATION_ONLY` | Sim contracts |

Every view marks current, proposed and planned elements, and a dashed arrow never implies a working integration. Mermaid sources live beside the documents they illustrate.

## Gap register

Sixteen items, of which six are P0. Priorities are proposed sequencing only, not baseline weights or task authorizations; each item becomes a task through the normal program procedure.

| ID | Gap | Priority | Owners | Route | Closure evidence |
| --- | --- | --- | --- | --- | --- |
| AG-01 | Approve the responsibility model (section 4) | P0 | Owner, all component maintainers | Decision record | Recorded decision; no contradicting ownership statement in any README or contract |
| AG-02 | Close the authority-chain gaps 2, 3 and 6 (section 5) and the Skill–Motion and Mind–Skill mappings; proceeds now, except the authorization-dependent parts, which wait for AG-10 | P0 | Motion, Skill, Mind | kritva-motion#76, kritva-mind#48 | Findings recorded on the issues; contract revisions; conformance tests |
| AG-03 | End-to-end safety view across the seven state models; software E-stop signal | P0 | Motion, Community, Skill | Community architecture | SAFETY-01 view marking each protection as specified, implemented or integrator responsibility; failure-case tests in software. A software E-stop signal is not a validated emergency-stop path. Physical allocation held (D-003, V2-M6, PD-002) |
| AG-04 | Timing-profile template and the first software profiles | P0 | Core, Motion, Sense, Community | Core and Community docs | Template; profiles with measurement method. Actuator-control profiles held with V2-M6 |
| AG-05 | HAL placement decision (options A, B, C) | P0 | Owner, Core, Community, Sense, Motion | Decision record | Recorded decision; C014/C015 evidence impact stated |
| AG-10 | Platform security boundary (identity, role, permission) | P0, blocks AG-02 authorization parts | Owner decides the home | Decision record, then the owning repository | Approved interface; Motion 16 and Skill 5.1/6.1 can be pinned |
| AG-06 | IPC classes and the data-plane transport gap | P1 | Core, Sense, Community | Community and Core docs | Transport-independent requirements; benchmark plan; technology decision only after results |
| AG-07 | Schema and version compatibility policy | P1 | Core, SDK, contract owners | Builds on Community 018-01 (D-227) | Policy; drift checks in CI |
| AG-08 | ROS 2 interoperability requirements and proof-of-concept plan | P1 | Community, Core, SDK | Community docs | Requirements note; mapping table; bridge test plan |
| AG-09 | Evidence-term mapping (section 9) | P1 | Sim, program | Program evidence policy | Mapping adopted; `SIMULATION_ONLY` unchanged |
| AG-14 | Architecture index linking views, contracts and decisions | P1 | Community | `docs/architecture/` | Index with status labels and snapshot SHAs |
| AG-15 | Refresh `REPOSITORY_ARCHITECTURE.md` to the multi-repository model; remove the nonexistent `docs/adr/` list | P1 | Community | Community PR | Merged PR; no reference to missing ADRs |
| AG-16 | Website architecture and developer links point to the GitHub index | P1 | Website | kritva-website PR | Links resolve to the index |
| AG-11 | Observability and time semantics | P2 | Core, Sense, Motion | Core and contracts | Common requirements; integration test |
| AG-12 | Deployment, provisioning and resource management | P2 | Community, Core, SDK | Community architecture | Deployment view; resource contract |
| AG-13 | Extension and plugin contracts | P2 | Skill, Core, SDK, Sense, Motion | Skill and Core | Extension manifest; conformance tests |

Two smaller fixes ride with AG-15: Core `ARCHITECTURE.md` section 2 still lists "Hardware Abstraction" in Core's role, and the Motion README header still reads "no backend" and "PLANNING" although KOS-MOTION-004 added a backend interface.

## Decision strategy

Gemini's ADR-0001 to ADR-0003 are not created: they mix valid questions with premature technology choices, and Community has no ADR folder. Central decisions go to kritva-program `v2/DECISIONS.md`; repository-local rationale stays in each repository's own format (for example `MOTION_DECISIONS.md`, Skill ADRs, SDK `docs/adr/`).

Decisions in order:

1. One record for the principles and directions (sections 3 and 16).
2. HAL placement (AG-05) and the security boundary's home (AG-10), each as its own record.
3. Authority-chain changes, decided in the Motion, Skill and Mind contracts through #76 and #48.
4. Real-time platform strategy, after timing profiles exist.
5. IPC technology per class, after benchmarks.
6. ROS 2 support matrix, after a prototype.
7. Simulator backend, through Sim's own process.

Each record states: context, question, options, constraints, decision, rationale, consequences, rejected alternatives, owner, approval authority, affected repositories and contracts, verification evidence, status and supersession. Each also states that it is interim D-047 owner approval, not independent review, and whether it changes any task credit, weight, baseline or gate (default: none).

## Phased roadmap

Four phases run in order, each closed by a gate, and hardware work sits behind a separate hold. P2 items (observability, deployment, compute, extensibility) follow Phase 3 and are not drawn.

1. **Phase 0 · Decisions and document fixes (P0).** One record for principles and directions; HAL placement record; security boundary home record. Refresh `REPOSITORY_ARCHITECTURE.md`, Core section 2 wording, the Motion README header and the website links. *Gate: decisions recorded in kritva-program.*
2. **Phase 1 · Contract deltas and safety view (P0).** Close the authority-chain gaps on kritva-motion#76 and kritva-mind#48; draft the security interface. End-to-end safety view across the seven state models; software E-stop signal; timing-profile template. *Gate: revised contracts with tests; Motion 16 can be pinned.*
3. **Phase 2 · Transport and interoperability (P1).** IPC classes and data-plane requirements; benchmarks on target hardware. ROS 2 requirements note and proof of concept; schema compatibility policy. *Gate: technology decision backed by results, or explicit deferral.*
4. **Phase 3 · Simulation evidence (P1).** Software and simulation scenarios for expiry, stale data, overload, restart and fault handling. Simulator backend chosen only through Sim's own process; all evidence labelled `SIMULATION_ONLY`.

**Held · Hardware-in-the-loop and physical validation.** Physical safety allocation, actuator-control timing, HIL and robot tests on identified hardware. Held under D-003 and V2-M6; needs PD-002 reopening criteria and an owner decision to start. Only after a PD-002 decision lifts the V2-M6 hold.

Phase 0 needs only owner decisions and documentation PRs, so it can start at once. Nothing in Phases 0 to 3 lifts the V2-M6 hold.

## Acceptance criteria

The gap-closure effort is ready for owner acceptance when every item below holds and has a linked record:

1. Each component has one responsibility statement and explicit non-ownership, matching its own contract or README.
2. Dependency directions are documented and checked for cycles and forbidden internal imports.
3. Mind has no actuator authority; Skill authorization and Motion validation are each specified in their own contracts.
4. Gaps 1 to 6 of section 5 are closed or recorded as accepted limitations, with the seven state models kept separate.
5. Timing profiles are workload- and platform-specific, measurable and linked to a reproducible method.
6. IPC classes are specified independently of any technology.
7. HAL placement and the security boundary's home are each decided in a kritva-program record.
8. Schema provenance, compatibility and conformance responsibilities are defined.
9. ROS 2 remains an optional boundary unless a later decision says otherwise.
10. `SIMULATION_ONLY` and the existing evidence terms are unchanged; no simulation is presented as physical validation.
11. Views mark implemented, proposed and planned elements and cite their source snapshot.
12. `REPOSITORY_ARCHITECTURE.md` and the website links are corrected.
13. No item is reported as centrally accepted, released, independently reviewed or physically validated without the matching record.

## Owner decisions requested

Items 1 to 9 go into one decision record; items 10 and 11 are separate records. None selects a technology.

| # | Decision | Proposed answer |
| --- | --- | --- |
| 1 | Use the seven-component terminology (Core, Sense, Mind, Motion, Skill, Sim, SDK)? | Yes; Sim and SDK stay separate |
| 2 | Adopt the responsibility model in section 4 as the baseline for maintainer review? | Yes |
| 3 | Adopt "Mind proposes; Skill authorizes and orchestrates; Motion controls"? | Yes; it restates existing contracts |
| 4 | Require safety enforcement that does not depend on Mind or Skill? | Yes; physical allocation stays held under V2-M6 |
| 5 | Require per-workload timing profiles instead of a universal 500 Hz to 1 kHz loop? | Yes |
| 6 | Defer IPC, IDL, OS and scheduler choices until requirements and evidence exist? | Yes |
| 7 | Adopt adapter-first, optional ROS 2 interoperability? | Yes |
| 8 | Keep `SIMULATION_ONLY` and map new terms onto existing evidence terms? | Yes |
| 9 | Keep Community as the architecture index and kritva-program as the only central decision log? | Yes |
| 10 | Where do the hardware abstraction and drivers live (options A, B, C)? | Owner choice; no recommendation |
| 11 | Which repository owns the platform security boundary, and is it P0? | P0; home is the owner's choice |

The record for items 1 to 9 states that it is interim D-047 owner approval, not independent review, and that it changes no task credit, weight, baseline or gate.

## Non-goals and deferrals

This proposal does not:

- approve or make any repository change;
- select iceoryx2, Zenoh, a DDS vendor, DMA-BUF, FlatBuffers, Cap'n Proto, Protocol Buffers, DLPack, PREEMPT\_RT or an RTOS;
- set a control-loop frequency;
- design a new command envelope or a unified safety state machine;
- choose the HAL placement or the security boundary's home;
- claim that Mind, Skill or Motion contracts are approved, or that Core's runtime is a real-time scheduler;
- claim simulator fidelity, hardware-in-the-loop or physical validation, or a safety case;
- start any work held under V2-M6, DEP-004 or PD-002;
- create an ADR numbering scheme in Community;
- authorize repositories, baselines, weights, releases or task credit.

## Sources

Repository documents, read from local clones on 2026-12-13 (GitHub links for reference):

- [kritva-motion `contract/MOTION_CONTRACT.md`](https://github.com/KritvaOS/kritva-motion/blob/main/contract/MOTION_CONTRACT.md) and [`README.md`](https://github.com/KritvaOS/kritva-motion/blob/main/README.md)
- [kritva-skill `contract/SKILL_CONTRACT.md`](https://github.com/KritvaOS/kritva-skill/blob/main/contract/SKILL_CONTRACT.md)
- [kritva-mind `contract/SEMANTICS.md`](https://github.com/KritvaOS/kritva-mind/blob/main/contract/SEMANTICS.md)
- [kritva-sense `contract/SENSE_CONTRACT.md`](https://github.com/KritvaOS/kritva-sense/blob/main/contract/SENSE_CONTRACT.md) and [`README.md`](https://github.com/KritvaOS/kritva-sense/blob/main/README.md)
- [kritva-sim `README.md`](https://github.com/KritvaOS/kritva-sim/blob/main/README.md)
- [kritvaos-community `docs/architecture/`](https://github.com/KritvaOS/kritvaos-community/tree/main/docs/architecture): `CROSS_CAPABILITY_ARCHITECTURE.md`, `REPOSITORY_ARCHITECTURE.md`, `runtime/RUNTIME_ARCHITECTURE.md`, `hardware/DRIVER_SAFETY_CONTRACT.md`, `hardware/DEVICE_ENDPOINT_ARCHITECTURE.md`, `KOS-I4_PROTOCOL.md`
- [kritva-core `ARCHITECTURE.md`](https://github.com/KritvaOS/kritva-core/blob/main/ARCHITECTURE.md)
- [kritva-program `v2/planning/PENDING_DECISIONS.md`](https://github.com/KritvaOS/kritva-program/blob/main/v2/planning/PENDING_DECISIONS.md)
- Joint reviews: [kritva-motion#76](https://github.com/KritvaOS/kritva-motion/issues/76), [kritva-mind#48](https://github.com/KritvaOS/kritva-mind/issues/48)

Program decisions read after the 2026-12-13 pull ([kritva-program `v2/DECISIONS.md`](https://github.com/KritvaOS/kritva-program/blob/main/v2/DECISIONS.md) at `28d06a5e`):

- D-218: Community-002 cross-capability architecture accepted as a 2026-12-08 snapshot
- D-223: software-only engineering work permitted under the D-003 mechanical HOLD
- D-226: KOS-SKILL-001 accepted; Skill contract stays PROPOSED 0.1.1-draft, provisional parts deferred
- D-227: execution of Community 018-01 (capability contract inventory and compatibility matrix) authorized

Reviews:

- Gemini, "Comprehensive Review of Current Public Data, Modular Architecture, and Strategic Strengths & Weaknesses", KRITVA-AUD-20261213-001, 2026-12-13.
- ChatGPT, "KritvaOS Architecture Gap Closure Proposal (v1)", Draft for Owner review, 2026-12-13.
- Claude and ChatGPT alignment on v1 (items C1 to C10), kritva-audit project, 2026-12-13.
