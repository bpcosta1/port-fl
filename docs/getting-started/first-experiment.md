# Your first experiment

!!! note "Status: Planned (Design exercise)"
    You can inspect, edit and syntax-check these experiment files today. Submission, testbed provisioning and NVFLARE execution are **Planned** and are not yet implemented in this checkout.

How many machines do you need to train a federated model on ten sites? In this walkthrough you describe **ten trainers**. PORT-FL is designed to add one server automatically and generate a testbed of eleven containers.

## 1. Start with a minimal Experiment

Choose [experiment.json](../examples/centralized/experiment.json) or [experiment.yaml](../examples/centralized/experiment.yaml). The examples below use the same settings in both formats. Assume the MNIST [NVFLARE Job](../reference/integrations/nvflare.md) can train on ten sites, supplies its own data and has a compatible default container environment.

```json
--8<-- "examples/centralized/experiment.json"
```

```yaml
--8<-- "examples/centralized/experiment.yaml"
```

Read the file from the inside out:

- `workload.fl` names the training application (`artifact://jobs/mnist-fedavg-v1`) and population (`10` trainers). Omitting `communication` selects centralized training.
- `execution` ends each Run when training finishes (`workload_complete`) or after `1h`, whichever comes first.
- `execution.seed` (`42`) gives compatible components the same starting value for random choices across Variants. If you omit `execution.seed`, PORT-FL generates a separate seed per Run.
- `outputs.fl` (`{}`) requests default FL evidence (events, scores, logs and the final checkpoint if the Job exports one). Every Run also saves a basic record automatically.
- `metadata` identifies the study. `variants.baseline` (`{}`) selects the baseline settings without changes.

## 2. Choose the infrastructure

To use compatible default containers, leave `testbed` omitted as written.

- To run on VMs or set custom CPU, memory or storage budgets, add [`testbed.defaults`](../reference/experiment-configuration/testbed.md#defaults).
- To place trainers on separate subnets, model a shared uplink bottleneck or add GHOSTS activity, declare explicit [`testbed.subnets` and `testbed.nodes`](../reference/experiment-configuration/testbed.md#subnets-and-nodes) and bind the server and trainers by name.

Before running a real trial on a future execution-enabled release, replace the illustrative Job URI with a registered Job, verify its site names and dependencies, and confirm that the target installation has room for all eleven nodes.

## 3. Ask a comparison question

Suppose you want to test: *Does doubling the client population increase time per round?*

Replace the `variants` block in your local copy with two named Variants:

```json
{
  "variants": {
    "ten_clients": {},
    "twenty_clients": {
      "workload": { "fl": { "clients": 20 } }
    }
  }
}
```

In YAML, replace the same block with the following.

```yaml
variants:
  ten_clients: {}
  twenty_clients:
    workload:
      fl:
        clients: 20
```

| Selected Variant | Trainers | Total nodes | Seed | Time limit |
| --- | --- | --- | --- | --- |
| `ten_clients` | 10 | 11 | 42 | 1 hour |
| `twenty_clients` | 20 | 21 | 42 | 1 hour |

Both Variants inherit the same Job, time limit and `execution.seed`. Verify that the Job supports twenty clients and emits round timing events. Also decide whether to hold **total dataset size** or **samples per client** fixed - changing the population changes both the aggregate compute budget and the work done per trainer.

## 4. Validate the file locally

For YAML, use your editor’s YAML syntax checker and check that the baseline contains an explicit `{}`. For JSON, run this command from the repository root with the path to your edited copy.

```bash
python3 -m json.tool docs/examples/centralized/experiment.json
```

Syntax checks alone cannot tell you whether the referenced Job exists or fits a testbed. See [Experiment configuration reference](../reference/experiment-configuration/index.md) for semantic rules and [Testing and quality](../development/testing.md#documentation) for the repository documentation validator.

## 5. Plan each Run

In the planned execution workflow:

1. Select one Variant (`ten_clients` or `twenty_clients`).
2. Review the resolved nodes, effective parameters, dataset hashes and infrastructure budget before launch.
3. Start one Run and wait for infrastructure and workload readiness before timing training.
4. Collect requested outputs before cleanup and note whether the Run completed or hit `max_duration`.
5. Repeat both Variants across several paired seeds and alternate execution order on shared hosts.

Continue to [Core concepts](../guide/concepts.md) for the research model behind Experiments, Variants and Runs, or follow the connected two-part study starting with [Capturing benign traffic](../guide/examples/capture-traffic.md).
