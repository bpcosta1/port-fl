# NVFLARE

!!! warning "Status: Proposal"
    The NVFLARE Job integration and startup-kit provisioning flow are **Proposals**. See [Experiment resolution - Distributed NVFLARE execution](../../architecture/experiment-resolution.md#distributed-nvflare-execution) for adapter internals.

An **NVFLARE Job** is the unit of federated learning work submitted to a PORT-FL deployment. It bundles one or more applications with instructions for where they run (for example, a server coordinating 20 rounds while each client trains an autoencoder on its local partition).

PORT-FL provisions the machines, stages data and context, generates startup kits and submits the Job. The same Job artifact can be reused across multiple Experiments.

## Division of responsibility

| Asset | Example | Responsibility |
| --- | --- | --- |
| Job artifact | `artifact://jobs/flow-autoencoder-v1` | Model, loss, optimizer, local training loop, server workflow, aggregation and metrics |
| Environment Library | `nvflare-pytorch:1.0.0` | Python, NVFLARE, ML libraries and required device drivers |
| Dataset Library | `dataset://ghosts-traffic/benign-train-v1` | Training inputs matching the schema expected by the Job |
| Experiment JSON | [Federated intrusion detection](../../guide/examples/train-nids.md) | Population, placement, hyperparameters, Variants, time limits and outputs |

Jobs that bundle or manage their own data can omit `workload.fl.datasets`; record the data version used inside the Job for reproducibility.

## Inspect a Job before upload

A conventional single-application NVFLARE Job follows this layout (filenames under `custom/` are illustrative):

```text
flow-autoencoder/
├── meta.json
├── portfl.json
└── app/
    ├── config/
    │   ├── config_fed_server.json
    │   └── config_fed_client.json
    └── custom/
        ├── model.py
        └── trainer.py
```

**Native NVFLARE metadata (`meta.json`)** tells NVFLARE where to deploy applications:

```json
{
  "name": "flow-autoencoder",
  "min_clients": 2,
  "deploy_map": { "app": ["@ALL"] }
}
```

`@ALL` targets every participant. `min_clients` is only a scheduling minimum - it does not create clients or guarantee how many updates arrive per round. Verify that site-targeted `deploy_map` entries match resolved node names or generated site IDs (`site-1`..`site-N`). See [NVFLARE Job metadata and deployment maps](https://nvflare.readthedocs.io/en/main/user_guide/core_concepts/job.html).

**Optional PORT-FL companion manifest ([portfl.json](../../examples/intrusion-detection/portfl.json))** declares compatible communication patterns, expected NVFLARE version, optional recommended `environment` and configurable hyperparameters. Ordinary Jobs with fixed settings do not require a `parameters` block. See [Hyperparameters](hyperparameters.md).

## Submission lifecycle

1. **Resolve participants:** Map trainers to `site-1`..`site-N` (generated) or declared nodes (explicit), add the server and any intermediate aggregators, and validate `meta.json` and `portfl.json`.
2. **Provision NVFLARE startup kits:** Generate the [NVFLARE project configuration and participant startup kits](https://nvflare.readthedocs.io/en/main/programming_guide/provisioning_system.html) for the verified experimental endpoints. Credentials stay private and never enter Experiment JSON or collected Run artifacts.
3. **Stage inputs and context:** Mount or copy each trainer's partition to `/data/input/` and inject `/run/portfl/context.json` with resolved parameters, identities and `seed`. Confirm all expected sites register before Job submission.
4. **Submit and observe:** Record the NVFLARE Job ID alongside the PORT-FL Run ID so server and client logs stay linked to the trial.
5. **Collect evidence:** Save requested [FL outputs](../experiment-configuration/outputs.md#workload-results-outputsfl-outputsghosts-outputscustom) before applying `cleanup_between_runs`.

## Measuring training rounds (`events.jsonl`)

Read `seed` from `/run/portfl/context.json` before initializing weights or sampling clients. To enable round-aligned infrastructure telemetry (as in [Client scaling](../../guide/examples/client-scaling.md)), emit newline-delimited JSON events to `/run/portfl/output/events.jsonl`:

```jsonl
{"timestamp":"2026-12-17T14:30:00Z","event":"round_start","round":5}
{"timestamp":"2026-12-17T14:30:42Z","event":"evaluation","round":5,"metrics":{"accuracy":0.943}}
{"timestamp":"2026-12-17T14:30:45Z","event":"round_end","round":5,"participants":10}
```

`outputs.fl.events` retains lifecycle boundaries (`round_start`, `round_end`, participation), while `outputs.fl.metrics` retains reported learning metrics (`accuracy`, `loss`). Even when both originate from `events.jsonl`, each switch is controlled independently.

## Centralized vs. hierarchical Jobs

A centralized Job can be reused for `communication.pattern: "hierarchical"` **only** if the application implements intermediate aggregation at parent clients. A network relay only forwards messages. See [NVFLARE client and communication hierarchies](https://nvflare.readthedocs.io/en/main/programming_guide/hierarchical_communication.html).

## Troubleshooting

| Symptom | First check |
| --- | --- |
| Job stays queued | Compare registered sites and resources against `min_clients`, `mandatory_clients`, `deploy_map` and `resource_spec`. |
| Participant fails on import | Confirm the selected container image or VM template includes the required Python/ML package versions. |
| All sites register but a round stalls | Check workflow contributor counts, parent-child bindings, participant logs and effective network links/policies. |
| Parameter override has no effect | Trace the value from [resolved parameters](hyperparameters.md) to the component constructor that consumes it. |
