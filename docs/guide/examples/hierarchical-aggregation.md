# Hierarchical aggregation

!!! note "Status: Planned"
    This study illustrates the planned PORT-FL workflow. VM provisioning and hierarchical NVFLARE execution are not yet implemented.

## 1. Research question

Does uneven client distribution across intermediate aggregators slow down hierarchical federated learning compared with balanced groups of the same total size?

## 2. Hypothesis

Placing half of the trainers under one aggregator (`6 / 4 / 2`) creates a load imbalance at the largest parent aggregator, increasing group completion variance and stretching overall round duration relative to balanced groups (`4 / 4 / 4`).

## 3. Prerequisites

- Execution environment supporting `runtime: "vm"` (DIATEAM with HAPI) and capacity for **16 VMs** (12 trainers + 3 intermediate aggregators + 1 root server, each 2 vCPU / 4 GiB RAM / 30 GiB storage).
- Packaged NVFLARE Job `artifact://jobs/hierarchical-fedavg-v1` implementing one level of intermediate aggregation (not a plain message relay).
- Dataset `dataset://cifar-10` and VM template `nvflare-pytorch:1.0.0`.

## 4. Experimental design

| Aspect | Setting |
| --- | --- |
| **Varies** | `workload.fl.communication.aggregators`: `3` automatic balanced groups of 4 (`balanced`) vs. named groups `campus: 6`, `hospital: 4`, `laboratory: 2` (`uneven`). |
| **Held fixed** | 12 trainers, 3 intermediate aggregators, 1 root server (16 total VMs), VM defaults, Job URI, Dirichlet (`alpha: 0.5`) partition strategy, `execution.seed: 42` and `max_duration: "1h"`. |

## 5. Configuration

Download [experiment.json](../../examples/hierarchical-aggregation/experiment.json).

```json
--8<-- "examples/hierarchical-aggregation/experiment.json"
```

## 6. Execution

1. Verify that the hierarchical Job accepts both automatically generated aggregator names (`balanced`) and named groups (`campus`, `hospital`, `laboratory` in `uneven`).
2. Run both Variants across multiple paired seeds, interleaving `balanced` and `uneven`.
3. Inspect resolved partition hashes before comparing accuracy to confirm all 12 trainers receive matching splits under the same seed.

## 7. Measurements

- **FL events (`outputs.fl.events: true`):** Round start/end timestamps, intermediate group completion times and participant updates. Checkpoints are disabled (`"none"`).
- **Node metrics (`outputs.metrics: {}`):** Default `5s` CPU, memory and network metrics on all 16 VMs.
- **Basic Run record:** Deterministic trainer-to-aggregator mapping, VM template versions and stop reasons.

## 8. Analysis

- Compare per-group aggregation latency (specifically the 6-client `campus` aggregator vs. the 2-client `laboratory` aggregator and the 4-client baseline groups).
- Compare overall round duration and wall-clock time to target validation quality across paired Runs.
- Check whether non-IID Dirichlet partitions combined with uneven group weights alter convergence behavior.

## 9. Limitations

- This generated testbed places all 16 VMs on one unconstrained experimental subnet; it measures **logical aggregation imbalance**, not WAN uplink savings.
- To study whether site-local aggregation reduces traffic across a constrained WAN link, use explicit subnets and links and place each intermediate aggregator on the trainers' side of the bottleneck.

## 10. Reproducibility

Preserve the Experiment JSON, VM template version, Job digest, exact trainer-to-aggregator assignment recorded by PORT-FL, Dirichlet partition hashes per trainer, `execution.seed` list and collection status for all outputs.
