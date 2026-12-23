# Datasets and partitioning

!!! note "Status: Planned"
    Automated dataset staging, partitioning and Dataset Library versioning are **Planned**. See [Workloads reference - Datasets](../../reference/experiment-configuration/workloads.md#datasets) for exact syntax.

In `workload.fl`, there are three ways to supply training data to clients. Pick one per resolved Variant:

| Option | Configuration | Best for |
| --- | --- | --- |
| **Job-managed data** | Omit `workload.fl.datasets` | Quick smoke tests or Jobs that bundle or fetch their own pinned dataset |
| **Partition one shared source** | `datasets.source` + `datasets.partition` | Controlled IID vs. non-IID comparisons on a single benchmark or captured dataset |
| **Assign per-trainer datasets** | `datasets.assignments` | Realistic multi-silo studies where each site holds its own dataset artifact |

## Choosing a partitioning strategy

When partitioning one shared `source` across trainers:

- **`iid`** - Randomly divides samples across trainers. Good baseline for comparable client distributions.
- **`stratified`** - Preserves class proportions across trainers where label counts allow.
- **`dirichlet`** - Samples per-client label proportions from a Dirichlet distribution controlled by positive `alpha`. Smaller `alpha` values generally produce stronger class imbalance.
- **`shards`** - Assigns grouped chunks of records to trainers (detailed shard configuration options remain under proposal).

## Holding splits fixed across repetitions

Set `partition.seed` separately from `execution.seed` whenever you want to compare training hyperparameters or repeated training seeds on the **exact same per-client data split**.

- If `partition.seed` is set, PORT-FL uses it for the split and uses `execution.seed` for model initialization and training randomness.
- If `partition.seed` is omitted, PORT-FL falls back to `execution.seed`.
- Changing `workload.fl.clients` changes the resulting partitions even with the same `partition.seed`. Always record and compare per-client partition hashes across Variants.

## Connecting traffic capture to ML training

Packet capture and flow extraction (`outputs.pcap`, `outputs.flows`) save raw Run artifacts - they do **not** automatically publish a labeled training dataset. Between a capture Experiment and a training Experiment:

1. Inspect capture completeness, gaps, unexpected endpoints and management-traffic exclusion.
2. Perform time- or session-aware train/calibration/test splits outside training and keep held-out splits completely separate from client mounts (`/data/input/`).
3. Fit feature scalers on training data only and record the preprocessing version.
4. Manually publish the frozen training split to the Dataset Library and pin its URI (`dataset://...`) in the training Experiment.

See [Capturing benign traffic](../examples/capture-traffic.md) and [Federated intrusion detection](../examples/train-nids.md) for a complete two-part example.

**Next:** [Variants and comparisons](variants.md).
