# Core concepts

!!! note "Status: Planned"
    This page explains the conceptual model behind PORT-FL's planned experiment platform. See [Current capabilities](../getting-started/current-capabilities.md) for what is implemented today.

PORT-FL organizes scientific work around a simple research hierarchy: an **Experiment** defines a study, **Variants** define the configurations you want to compare, and **Runs** are the individual bounded executions that produce evidence.

```text
Experiment
├── Baseline Variant
│   ├── Run 1 (seed 17)
│   └── Run 2 (seed 29)
└── Alternative Variant
    ├── Run 3 (seed 17)
    └── Run 4 (seed 29)
```

## The research model

| Concept | What it means for your study |
| --- | --- |
| **Experiment** | Your research question, time limit (`max_duration`), stop condition, cleanup policy between runs and baseline configuration. Contains one baseline Variant and zero or more alternative Variants (single-variant Experiments are used for bounded dataset capture). |
| **Variant** | One concrete runnable configuration inside an Experiment. Alternative Variants specify only overrides over the baseline - such as a learning rate, aggregation topology, dataset split or link upload cap - so unintended differences can be flagged before launch. |
| **Run** | One bounded execution attempt of a single Variant. Each Run pins its effective configuration, software digests, dataset or partition hashes, random seed, observed network conditions and collected outputs under its own Run ID so later edits never invalidate past trials. |

For example, the [federated intrusion detection study](examples/train-nids.md) defines two Variants (`baseline` and `lower_rate`). Repeating each three times with paired seeds produces six Runs. All six can reference the same frozen training dataset version even if every Run provisions fresh infrastructure.

## How infrastructure supports each Run

Two infrastructure concepts sit underneath a Run so you can reuse topologies without confusing a reusable blueprint with a live allocation:

| Concept | What it means for your study |
| --- | --- |
| **Testbed Definition** | A reusable declarative description of the machines (`container` or `vm` runtime and CPU/memory/storage budgets), subnets, named network links, scheduled link changes and firewall rules. Saving edits preserves earlier versions for traceability. |
| **Deployment** | One live, provisioned instance of a saved Testbed Definition. Between Runs, the Experiment's cleanup policy (`teardown`, `reset_workloads` or `keep`) determines whether each Run creates a fresh Deployment or reuses a verified compatible one. |

For FL-only studies, you do not have to write a Testbed Definition by hand: give a client count and PORT-FL generates a compatible Testbed Definition automatically. Generated testbeds follow the exact same Deployment and Run lifecycle as explicit ones.

### Containers vs. virtual machines

Choose **`container`** when every experimental participant runs as a containerized process. Choose **`vm`** when each participant requires its own full operating system (for example, Windows workstations running GHOSTS). Every node in a single Deployment uses the same runtime; studies that combine VM traffic capture with container FL training connect two separate Experiments through a versioned dataset.

Interested in how PORT-FL maps containers and VMs onto single-host or cyber range installations? See [Architecture overview](../architecture/overview.md) and [Provisioning and lifecycle](../architecture/provisioning.md).

## Resource libraries

Four planned libraries let research teams reuse building blocks across studies:

| Library | URI prefix / identifier | Contains |
| --- | --- | --- |
| **Environment Library** | `<name>:<version>` (e.g. `nvflare-pytorch:1.0.0`) | Container images and VM templates with required software preinstalled |
| **Application Library** | `artifact://jobs/`, `artifact://timelines/`, `artifact://scripts/` | Packaged NVFLARE Jobs, GHOSTS timelines and custom Python scripts |
| **Dataset Library** | `dataset://` | Uploaded datasets, saved partitions and manually published datasets from earlier Runs |
| **Testbed Library** | Reusable saved definitions | Named network topologies and infrastructure blueprints |

## Next steps

- Learn how to choose workloads, topologies, datasets and outputs in [Designing experiments](designing/workloads.md).
- Read [Reproducibility](reproducibility.md) for seed pairing, pinning and repetition practices.
- See the [Conceptual domain model](../architecture/domain-model.md) for formal entity lifecycles and diagrams.
