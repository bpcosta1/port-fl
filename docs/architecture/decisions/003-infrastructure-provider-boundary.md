# 003 - K3s host provisioning and workload placement

**Status** Accepted

## Context

PORT-FL must run on operator-supplied infrastructure and also use DIATEAM HAPI where a cyber range supplies the compute. A participant is a logical learning role. Its placement can change between studies.

## Decision

Use HAPI for execution-environment VM lifecycle and Kubernetes for participant Pod lifecycle. Start with one reusable K3s server VM. Add worker VMs before a Run when required by its declared placement or capacity. Standalone installations supply the execution hosts directly. Keep provider credentials and identifiers within the management installation.

## Consequences

The same workload definitions apply in either environment. A planned worker can host several participants. Acquiring a worker requires cluster bootstrap and experimental path checks. Provisioning a VM for each participant and reactive scaling during training are outside the agreed scope. [Execution environments](../provisioning.md#execution-environments) · [Multi-host placement](../experimental-network.md#multi-host-placement)

The location of the management installation remains an [open decision](../provisioning.md#open-decision-management-placement-and-dashboard-access).
