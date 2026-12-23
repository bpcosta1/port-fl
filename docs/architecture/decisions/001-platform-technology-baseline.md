# 001 - Platform technology baseline

**Status** Accepted

## Context

Researchers need to define topologies and bounded Experiments in files, run them through a CLI and inspect results in a web console. PORT-FL needs a self-hosted environment that runs federated learning, traffic generation and custom scripts under controlled network conditions.

## Decision

| Component | Technology |
| --- | --- |
| Web console | React and TypeScript |
| Interactive topology viewer | React Flow for [resolved network previews](005-researcher-interfaces.md) |
| Experiment & testbed specification | JSON or YAML files through the CLI and Python SDK, with one Pydantic-backed JSON schema |
| Backend | FastAPI and Python |
| Database | PostgreSQL (structured JSONB for versioned specs and evidence) |
| ORM and migrations | SQLAlchemy and Alembic |
| Container orchestration | K3s on one operator-supplied host or on one or more DIATEAM host VMs |
| Infrastructure orchestration | PORT-FL controller with separate infrastructure, runtime and network provider interfaces |
| Container networking | Shared K3s integration, with Clabernetes as the preferred candidate pending validation |
| Range infrastructure | DIATEAM HAPI for K3s host VMs or dedicated VM nodes and their range networks |
| Workload execution | Uniform node execution contract with pluggable workload adapters (FL frameworks, traffic/dataset generators such as GHOSTS, custom wrappers and passive observers) |
| Packaging and deployment | Containers and Helm |

## Consequences

Both installation modes share the container execution path. DIATEAM can also run full-OS experiments on dedicated VMs. Management traffic and experimental traffic use separate paths in every mode.

The earlier design required a custom Network Agent, Multus and Open vSwitch. Keep that approach as a fallback if the [network prototype](../experimental-network.md#prototype-acceptance-checks) exposes gaps. The accepted [provider boundaries](003-infrastructure-provider-boundary.md) and [workload contract](004-framework-independent-execution.md) allow the networking implementation to change without changing [Experiment resolution](../experiment-resolution.md).
