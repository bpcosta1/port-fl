# Experiment configuration overview

!!! warning "Status: Proposal"
    This section is the authoritative reference for the proposed PORT-FL Experiment configuration format. Examples use illustrative resource identifiers and cannot yet be executed in this checkout. See [Experiment resolution](../../architecture/experiment-resolution.md) for internal backend validation and resolution algorithms.

Choose **JSON or YAML** for your Experiment. Both formats describe one object containing four required top-level sections (`metadata`, `execution`, `workload`, `variants`) and two optional sections (`testbed`, `outputs`).

## Minimal annotated example

Download [experiment.json](../../examples/centralized/experiment.json) or [experiment.yaml](../../examples/centralized/experiment.yaml). Both describe the same ten-client study.

```json
--8<-- "examples/centralized/experiment.json"
```

| Section | Required | Responsibility | Reference page |
| --- | --- | --- | --- |
| `metadata` | Yes | Short identifier, display title and optional research question | [Metadata and execution](metadata-and-execution.md) |
| `execution` | Yes | Stop condition, time limit, default random seed and cleanup policy | [Metadata and execution](metadata-and-execution.md) |
| `testbed` | No | Compute defaults, subnets, nodes, links, schedules, `client_links` and firewall policy | [Testbed](testbed.md) |
| `workload` | Yes | One or more modules: `fl`, `ghosts`, `custom` | [Workloads](workloads.md) |
| `outputs` | No | Optional captures, flow extraction, node/link metrics and workload artifacts | [Outputs](outputs.md) |
| `variants` | Yes | Baseline (`{}`) and named override patches for controlled comparisons | [Variants](variants.md) |

## JSON and YAML

The planned CLI and Python SDK will accept `.json`, `.yaml` and `.yml` files. Here is the YAML equivalent of the JSON example above.

```yaml
--8<-- "examples/centralized/experiment.yaml"
```

Use one Experiment per file. Both formats share the same fields, types, defaults and Variant rules. The SDK submits JSON to the API, so switching formats requires no changes to the backend or workload.

- Use unique string keys and JSON-compatible values. Keep counts numeric and quote strings that could be mistaken for numbers or booleans.
- Write `baseline: {}` for an unchanged baseline. An empty YAML value (`baseline:`) means `null`, which has a different meaning in [Variant overrides](variants.md).
- YAML comments stay in the source file. Keep that file in version control if you want to preserve notes and formatting alongside the stored JSON.

## Notation and syntax rules

- **Dot paths** indicate nesting: `workload.fl.job` refers to the `job` field inside `fl` inside `workload`.
- **Angle brackets** (`<name>`) denote user-chosen map keys: `testbed.nodes.<name>.subnet` becomes `testbed.nodes.win1.subnet` for a node named `win1`.
- **Durations** are quoted strings such as `"5s"`, `"30m"` or `"2h"`.
- **Empty objects (`{}`)** are meaningful:
    - A Variant with `{}` runs the baseline unchanged.
    - A subnet with `{}` receives automatic CIDR allocation.
    - An output category with `{}` (such as `"fl": {}` or `"pcap": {}`) enables that category with all default settings.
- In JSON files, omit comments and trailing commas.

## Stored resource URIs

Experiments reference reusable assets from the [four planned libraries](../../guide/concepts.md#resource-libraries) using URI syntax (`scheme://collection/name`):

| Scheme | Library | Examples |
| --- | --- | --- |
| `artifact://` | Application Library | `artifact://jobs/mnist-fedavg-v1`, `artifact://timelines/office.json`, `artifact://scripts/sensor.py` |
| `dataset://` | Dataset Library | `dataset://cifar-10`, `dataset://ghosts-traffic/benign-train-v1` |
| `<name>:<version>` | Environment Library | `nvflare-pytorch:1.0.0`, `win11-ghosts:1.0.0` |
| `node://<node_name>` | Resolved testbed IP (inside `workload.custom` parameters only) | `node://collector_1` |

PORT-FL resolves each URI at Run launch time and pins the immutable version and content hash in the Run record.
