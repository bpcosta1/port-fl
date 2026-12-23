# Federated intrusion detection

!!! note "Status: Planned (Local hyperparameter exercise Available)"
    This study is part 2 of the intrusion detection workflow (following [Capturing benign traffic](capture-traffic.md)). FL execution is **Planned**, while the [local hyperparameter merge exercise](../../reference/integrations/hyperparameters.md#try-it-locally) runs today with Python 3.

## 1. Research question

When a federated autoencoder learns normal workstation flows from four clients, how does lowering the learning rate from `0.001` to `0.0003` affect the false-positive rate on held-out benign flows?

## 2. Hypothesis

A lower learning rate (`0.0003`) produces smoother optimization at fixed training budget (`20` rounds x `2` local epochs), changing reconstruction error tails and therefore the false-positive rate under a fixed calibration percentile rule.

## 3. Prerequisites

- Frozen training, calibration and test flow splits prepared from [Capturing benign traffic](capture-traffic.md), with the training split published to the Dataset Library (`dataset://ghosts-traffic/benign-train-v1`).
- Container execution environment (`runtime: "container"`) with room for 5 containers (4 trainers + 1 server) using `nvflare-pytorch:1.0.0`.
- Packaged [NVFLARE Job](../../reference/integrations/nvflare.md) `artifact://jobs/flow-autoencoder-v1` implementing the autoencoder, reading staged data from `/data/input/`, reading `seed` and `parameters` from `/run/portfl/context.json`, and exporting a final checkpoint. The repository provides the configuration files and sample [portfl.json](../../examples/intrusion-detection/portfl.json) manifest only.

## 4. Experimental design

Only the frozen dataset crosses from part 1 into part 2; the four capture VMs are released and training runs on five lightweight containers.

| Variant | Global rounds (`num_rounds`) | Local epochs (`local_epochs`) | Learning rate (`learning_rate`) |
| --- | --- | --- | --- |
| `baseline` | `20` (from Experiment baseline) | `2` (from `portfl.json` default) | `0.001` (from Experiment baseline) |
| `lower_rate` | `20` (inherited) | `2` (from `portfl.json` default) | `0.0003` (Variant override) |

**Held fixed:** Frozen training dataset (`dataset://ghosts-traffic/benign-train-v1`), 4 trainers, `iid` split with `partition.seed: 42`, `execution.seed: 17`, Job URI, model architecture and initialization, `cleanup_between_runs: "teardown"`, and the calibration/test evaluation protocol.

## 5. Configuration

Download [training.json](../../examples/intrusion-detection/training.json) and the Job parameter manifest [portfl.json](../../examples/intrusion-detection/portfl.json).

```json
--8<-- "examples/intrusion-detection/training.json"
```

??? example "Job hyperparameter manifest (`portfl.json`)"
    ```json
    --8<-- "examples/intrusion-detection/portfl.json"
    ```

You can verify the exact resolved parameter values locally right now with the [hyperparameter resolution exercise](../../reference/integrations/hyperparameters.md#try-it-locally).

## 6. Execution

1. Verify that calibration and test splits are **not** mounted into `/data/input/`.
2. Run `baseline` and `lower_rate` with `execution.seed: 17` and `partition.seed: 42`.
3. Repeat both Variants across several new paired `execution.seed` values while holding `partition.seed: 42` fixed to measure training variance on the same data split.
4. Check whether observed differences persist on an independent fresh capture from part 1.

## 7. Measurements

- **FL outputs (`outputs.fl`):** `events`, `metrics`, `logs` and `checkpoints: "final"`.
- **Basic Run record:** Effective resolved parameters, Job digest, `portfl.json` hash, per-client partition hashes, completed rounds and stop reason.

## 8. Analysis

1. Confirm every evaluated Run completed cleanly and exported its final checkpoint (`collection status: complete`). Keep timed-out Runs visible rather than substituting earlier checkpoints.
2. For each trained checkpoint, compute reconstruction errors on the **calibration split** and set the anomaly threshold to the 99th percentile (fix this rule before inspecting the test split).
3. Score every flow in the unseen **benign test split** and count alerts exceeding that model's threshold.
4. Compute the false-positive rate as `alerts / benign_test_flows` (for example, 12 alerts among 800 flows = `1.5%`, illustrative) and report both numerator, denominator, runtime and spread across paired seeds.

## 9. Limitations

- Partitioning one capture across four clients simulates four partitions of a shared dataset, **not** four independently observed organizations.
- Benign traffic alone cannot establish attack recall, precision on mixed traffic or overall intrusion detection effectiveness. Those claims require a separate labeled mixed-traffic evaluation set.
- A high reconstruction error signals a deviation from the learned benign baseline, not proof of malicious activity.

## 10. Reproducibility

Preserve `training.json`, `portfl.json`, the Job digest, container image digest, dataset URIs and hashes for train/calibration/test splits, per-client partition hashes, all paired `execution.seed` values, calibration thresholds, and full results including any timeouts.

**Next:** [Interpreting results](../interpreting-results.md) or [Reproducibility](../reproducibility.md).
