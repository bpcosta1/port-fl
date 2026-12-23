# System overview

!!! note "Status: Planned"
    This page describes PORT-FL's target system architecture. See [Current capabilities](../getting-started/current-capabilities.md) for what is implemented today and [Developer getting started](../development/getting-started.md) to contribute.

PORT-FL has one codebase and two planned installation modes. **Standalone** runs container experiments on a Linux host supplied by the operator. **DIATEAM** can acquire hosts for those same container experiments or provision a dedicated VM for each experimental node.

## How the installations fit together

| Installation and runtime | Who supplies compute? | Who runs the workload? | Who builds the experimental network? |
| --- | --- | --- | --- |
| Standalone, containers | Operator | Kubernetes on K3s | Shared container network provider |
| DIATEAM, containers | HAPI provisions K3s host VMs | Kubernetes on K3s | Same container network provider |
| DIATEAM, VMs | HAPI provisions each node | Guest execution inside each VM | DIATEAM through HAPI, subject to range capabilities |

[Clabernetes](experimental-network.md#container-node-ownership) is the preferred candidate for the shared container network provider. For container experiments in DIATEAM, the range connects the host VMs while the container network provider builds the experimental links inside the cluster.

Researchers describe the same Experiment in either installation. The operator configures providers, permissions and quotas. The [capability matrix](provisioning.md#capability-matrix) explains which requirements must be verified before launch.

## Components

![PORT-FL management services and provider interfaces](diagrams/generated/system-context.svg)

Arrows show management interactions. The [experimental network diagram](experimental-network.md) follows workload traffic.

| Component | Responsibility |
| --- | --- |
| CLI and agent skill | Researchers use the CLI to plan and run studies from files. The skill guides agents through the same commands. |
| Python SDK | Load JSON or YAML and call the research API on behalf of the CLI, Python scripts and notebooks. |
| Web client | Inspect topologies and Variant differences, monitor Runs, compare results and manage artifacts and accounts. |
| Public REST API | Serve the SDK, web client and authorized research programs on the private management network. |
| Backend and persistence | FastAPI validates requests. PostgreSQL stores versioned definitions, desired and observed Deployment state, artifact references and Run evidence. |
| Infrastructure controller | Check capabilities, plan capacity, reconcile resources through the [three provider interfaces](decisions/003-infrastructure-provider-boundary.md) and report readiness. |
| Run orchestration | Prepare inputs, start observers and workloads through the runtime provider, enforce time limits, collect evidence and apply cleanup policies. |
| Workload adapters | Translate an NVFLARE Job, GHOSTS timeline or custom task into the [common node execution contract](decisions/004-framework-independent-execution.md). |

## From intent to a Run

The researcher defines a testbed explicitly or lets PORT-FL derive one from the selected Variant. The **research client** represents any caller of the [public REST API](decisions/005-researcher-interfaces.md). The web client and Python SDK call it directly. The CLI uses the SDK, and an agent following the skill uses the CLI.

[![A successful Run from Experiment upload through provisioning, workload execution and cleanup](diagrams/generated/run-lifecycle.svg)](diagrams/generated/run-lifecycle.svg)

[Open the sequence diagram at full size](diagrams/generated/run-lifecycle.svg)

Read one branch in each **alt** block. The first selects compute. The second selects how to prepare nodes and connect them. For example, on DIATEAM with containers, `InfrastructureProvider` acquires K3s hosts through HAPI. Follow the same container branch as Standalone from there. In the [proposed Clabernetes integration](experimental-network.md#container-node-ownership), `RuntimeProvider` supplies Pod requirements and `NetworkProvider` submits the combined node and link definitions once. With dedicated VMs, HAPI serves both infrastructure and network roles.

Each path shows a successful Run. Once the infrastructure controller verifies node placement and network conditions, it tells the Run orchestrator that **the Deployment is ready**. The orchestrator can then start monitoring and launch the workload.

### Lifecycle checkpoints

1. **Resolve the Variant.** Generate nodes from an FL client count or validate explicit assignments. Check the [effective configuration](experiment-resolution.md#baseline-and-variant-resolution) against the target installation.
2. **Prepare the Deployment.** Outside the HTTP request lifecycle, the controller secures capacity, provisions nodes and verifies placement, connectivity, isolation and capture points.
3. **Run the workload.** Stage data and node context, start observers, then start the workload. Record events, metrics and infrastructure changes until completion or the time limit.
4. **Preserve evidence.** Collect artifacts before cleanup. [Provisioning and lifecycle](provisioning.md) distinguishes resources owned by one Deployment from clusters shared across Runs.

See [Researcher interfaces and public API](decisions/005-researcher-interfaces.md) for the CLI and SDK responsibilities. For implementation boundaries, see [Code organization](code-organization.md).
