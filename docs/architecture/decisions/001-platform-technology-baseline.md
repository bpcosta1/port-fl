# 001 - Platform technology baseline

**Status** Accepted

## Context

PORT-FL needs a web editor for declarative topologies and a self-hosted environment that runs distributed workloads with controllable network conditions.

## Decision

| Component | Technology |
| --- | --- |
| Web console | React and TypeScript |
| Interactive topology editor | React Flow |
| Backend | FastAPI and Python |
| Database | PostgreSQL |
| ORM and migrations | SQLAlchemy and Alembic |
| Container orchestration | Kubernetes, with single-node K3s as the reference distribution |
| Infrastructure orchestration | Kubernetes API and a dedicated infrastructure controller |
| Host networking management | Dedicated Network Agent |
| Virtual switches | Open vSwitch |
| Secondary Pod network interfaces | Multus CNI and OVS CNI |
| Switch-to-switch links | Linux veth pairs |
| Network condition emulation | Linux Traffic Control and NetEm |
| Synthetic background traffic | Containerized traffic generation tools |
| FL execution | Framework-independent application integration boundary |
| Packaging and deployment | Containers and Helm |

## Consequences

The reference environment uses a single Linux host and host-local experimental switching. The network stack needs host-level access for OVS and traffic control, isolated behind the Network Agent. Cluster management traffic and experimental traffic have separate paths. The infrastructure and application boundaries support additional integrations when their requirements justify them. See the [experimental network](../experimental-network.md).
