# Workloads and participants

!!! note "Status: Planned"
    Workload module orchestration is **Planned**. See the [Workloads reference](../../reference/experiment-configuration/workloads.md) for exact JSON fields and validation rules.

Every Experiment declares one or more modules under `workload`: federated learning (`workload.fl`), simulated user activity (`workload.ghosts`) or custom Python scripts (`workload.custom`). Output collection (`outputs`) is configured separately and does not count as a second workload.

## Choosing your workload mix

| Study goal | Workload modules | Testbed requirement |
| --- | --- | --- |
| Pure federated learning (centralized or hierarchical) | `workload.fl` | Generated testbed (client count) or explicit testbed (named nodes) |
| Benign traffic capture for dataset creation | `workload.ghosts` | Explicit VM testbed |
| Custom sensor, log generator or synthetic workload | `workload.custom` | Explicit container or VM testbed |
| FL training alongside enterprise background traffic | `workload.fl` + `workload.ghosts` (+ optional `workload.custom`) | Explicit VM testbed (all nodes in one Deployment share a runtime) |

## Centralized vs. hierarchical FL

In `workload.fl`, `clients` counts **training clients only**. The root server and any intermediate aggregators are additional nodes.

- **Centralized training** (default): all trainers exchange updates directly with one server. For `clients: 10`, PORT-FL creates 11 nodes (10 trainers + 1 server).
- **Hierarchical training**: adds one intermediate aggregation layer (`communication.pattern: "hierarchical"`). Each trainer belongs to exactly one aggregator group. For `clients: 12` and `aggregators: 3`, PORT-FL creates 16 nodes (12 trainers + 3 aggregators + 1 server).

Make sure your packaged [NVFLARE Job](../../reference/integrations/nvflare.md) actually implements hierarchical aggregation at parent clients. A network relay only forwards packets and cannot turn a centralized Job into a hierarchical one.

## Combining workloads safely

All nodes inside a single Deployment must use the **same compute runtime** (`container` or `vm`). Because GHOSTS runs on workstation VMs:

- To run FL and GHOSTS **simultaneously** in one Experiment, set `runtime: "vm"` for all nodes (see [Enterprise network](../examples/enterprise-network.md)).
- To capture traffic on VMs and train FL on **containers**, split the workflow into two sequential Experiments connected through a versioned dataset (see [Capturing benign traffic](../examples/capture-traffic.md) -> [Federated intrusion detection](../examples/train-nids.md)).

**Next:** [Testbeds and network conditions](testbeds-and-networking.md).
