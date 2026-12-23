# Client scaling

!!! note "Status: Planned"
    This study illustrates the planned PORT-FL workflow. Submission, container scaling and telemetry collection are not yet implemented.

## 1. Research question

How does increasing the federated training population from 10 to 50 and 100 clients affect time per round, aggregate infrastructure utilization and model validation quality?

## 2. Hypothesis

Increasing client count on a fixed dataset increases server coordination overhead and aggregate network traffic per round, lengthening round duration while changing per-client sample counts and convergence speed.

## 3. Prerequisites

- Packaged NVFLARE Job `artifact://jobs/cifar10-fedavg-v1` supporting up to 100 clients and emitting `round_start` / `round_end` events in `events.jsonl`.
- Dataset `dataset://cifar-10` registered in the Dataset Library.
- Container environment `nvflare-pytorch:1.0.0`.
- Execution capacity for the largest Variant: 100 trainers + 1 server = **101 containers** (202 vCPUs and 404 GiB memory before cluster overhead). Standalone requires fitting on one host; DIATEAM can request additional K3s worker VMs within quota before launch.

## 4. Experimental design

| Aspect | Setting |
| --- | --- |
| **Varies** | `workload.fl.clients`: `10` (`clients_10`), `50` (`clients_50`) and `100` (`clients_100`). |
| **Held fixed** | Job URI, source dataset (`cifar-10`), `iid` partition strategy, `execution.seed: 42`, `num_rounds: 50`, `local_epochs: 3`, per-node resource budget (2 vCPU, 4 GiB RAM, 10 GiB storage) and `max_duration: "1h"`. |
| **Note on confounders** | Because one fixed dataset is partitioned across more trainers, each trainer receives fewer samples as `clients` grows, while total compute scales linearly with node count. |

## 5. Configuration

Download [experiment.json](../../examples/client-scaling/experiment.json).

```json
--8<-- "examples/client-scaling/experiment.json"
```

## 6. Execution

1. Validate JSON syntax and verify target cluster capacity for `clients_10`, `clients_50` and `clients_100` before launching.
2. Execute each Variant once per seed across at least three paired seeds (for example, `42`, `101`, `202`), alternating Variant order if running on shared hosts.
3. Keep the default `cleanup_between_runs: "teardown"` policy so each population provisions fresh containers.

## 7. Measurements

- **FL events and metrics (`outputs.fl`):** Round boundaries, participant counts per round and validation scores. Checkpoints are disabled (`"none"`) to save storage.
- **Node metrics (`outputs.metrics`):** CPU, memory and experimental network counters sampled every `5s` across all resolved nodes.
- **Basic Run record:** Resolved node placement, host allocation, partition hashes, stop reason and duration.

## 8. Analysis

- Compare median and tail round durations across `clients_10`, `clients_50` and `clients_100`.
- Inspect `fl-server` CPU, memory and ingress network utilization aligned with `round_end` timestamps to identify aggregation bottlenecks.
- Plot validation quality against both **round index** and **wall-clock time**, keeping timed-out Runs visible.

## 9. Limitations

- Partitioning one fixed dataset reduces samples per trainer as population increases; results cannot separate population overhead from smaller per-client dataset size unless you run a companion study holding samples-per-client constant.
- Generated testbeds apply no artificial link impairments; real WAN bottlenecks require explicit `testbed.links` or `testbed.client_links`.

## 10. Reproducibility

Preserve the Experiment JSON, container image digest for `nvflare-pytorch:1.0.0`, Job digest, dataset version hash, per-client partition hashes for each population size, actual K3s worker placement, seeds, and collection status for `outputs.metrics` and `outputs.fl`.
