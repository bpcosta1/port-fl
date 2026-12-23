# 003 - Infrastructure, runtime and network providers

**Status** Accepted for the provider boundaries and execution modes. Clabernetes is the preferred container networking candidate pending [prototype validation](../experimental-network.md#prototype-acceptance-checks).

## Context

PORT-FL must run on a single Linux host and on GECAD's DIATEAM cyber range. The same container Experiment should work in both places when capacity and networking allow. Some studies need a full operating system for each participant, such as a Windows workstation running GHOSTS.

A VM can serve two different purposes. A K3s host VM supplies capacity for several experimental nodes. A VM selected by `runtime: "vm"` is itself one experimental node.

## Decision

Use one codebase with two installation modes. Select providers from the installation configuration and the resolved Testbed Definition. Keep provider names, cluster configuration, range identifiers and credentials out of researcher JSON.

| Provider contract | Responsibility | Planned implementations |
| --- | --- | --- |
| `InfrastructureProvider` | Acquire, inspect and release VMs, including host connectivity and template selection. | DIATEAM via HAPI. Standalone uses an existing host and needs no VM provider. |
| `RuntimeProvider` | Prepare the node environment, stage inputs, start and stop processes, inspect status and retrieve outputs. | Kubernetes for containers, guest bootstrap and execution for VMs. |
| `NetworkProvider` | Realize and observe experimental links, routing, isolation, conditions and capture points. | Clabernetes on K3s if validated, DIATEAM via HAPI for VM nodes where available. |

These interfaces separate responsibilities inside the backend. A single DIATEAM integration can implement both VM provisioning and experimental networking. Each managed resource has one owner. In the [Clabernetes design](../experimental-network.md#container-node-ownership), the runtime and network providers contribute to one node definition.

### Installation modes

- **Standalone** uses an operator-supplied single-node K3s cluster. Reject VM nodes and requests that exceed available capacity.
- **DIATEAM with containers** uses HAPI to acquire a reusable K3s server VM and add worker VMs before a Run when necessary. Use the same Kubernetes runtime and experimental network provider as Standalone. HAPI supplies connectivity between hosts.
- **DIATEAM with VMs** uses HAPI to create a dedicated VM per experimental node and connect it to range networks. This path requires no K3s cluster.

Every Deployment uses one runtime (`mixed_runtimes: false`). Check the combined capabilities of the selected providers before provisioning. Report any unmet requirement without silently changing runtimes or dropping a requested network condition.

## Consequences

- PORT-FL plans capacity before launch. It records actual placement and any drift during a Run. Reactive autoscaling during a Run is outside scope.
- A study can [capture traffic on VMs](../../guide/examples/capture-traffic.md) and [train on containers](../../guide/examples/train-nids.md) in separate Runs connected by a versioned dataset. This avoids bridging Pods and VM nodes in one Deployment.
- A future hypervisor such as Proxmox VE could supply K3s hosts through the infrastructure contract. Offering VM-per-node experiments would also require compatible guest execution and network capabilities.
- GECAD must confirm range permissions, host connectivity, VM networking features and [management placement](../provisioning.md#open-decision-management-placement-and-dashboard-access). The [capability matrix](../provisioning.md#capability-matrix) records the intended combinations.
