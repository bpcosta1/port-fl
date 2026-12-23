# Workloads

!!! warning "Status: Proposal"
    This page defines the proposed `workload` section covering `workload.fl`, `workload.ghosts` and `workload.custom`.

Include at least one module under `workload`. Only `workload.fl` used alone supports an automatically generated testbed; adding `ghosts` or `custom` requires explicit `testbed.subnets` and `testbed.nodes`.

## Federated learning (`workload.fl`)

Runs a packaged [NVFLARE Job](../integrations/nvflare.md). Decentralized FL workflows are deferred to future versions.

### Clients and communication

`clients` always counts **training clients only**. The root server and intermediate aggregators are additional nodes.

| Field under `workload.fl` | Generated testbed | Explicit testbed |
| --- | --- | --- |
| `job` | Required `artifact://` URI to a packaged NVFLARE Job | Same |
| `clients` | Positive integer (`site-1`..`site-N`) | List of distinct trainer node names (may be omitted if named `aggregators` groups enumerate every trainer) |
| `communication.pattern` | `"centralized"` (default) or `"hierarchical"` | Same |
| `communication.server` | Omit (PORT-FL creates `fl-server`) | Required root server node name for both patterns |
| `communication.aggregators` | Omit for centralized; positive integer count or `{ "<group>": { "clients": <count> } }` map for hierarchical | Omit for centralized; `{ "<aggregator_node>": { "clients": ["<trainer>", ...] } }` map for hierarchical |

Rules for hierarchical aggregation:

- Each group requires at least one trainer.
- Group counts must sum to `clients` (generated) and every trainer must belong to exactly one group (explicit).
- Server, aggregator and trainer roles must map to distinct nodes.
- The Job must implement intermediate aggregation at parent clients; a network relay alone does not aggregate updates.

### Datasets

Omit `workload.fl.datasets` when the Job supplies its own data. Otherwise choose **either** `source` + `partition` **or** `assignments` (never both). URIs accept `dataset://` or `artifact://`.

#### Partition one source (`datasets.source` + `datasets.partition`)

| Field | Required | Values / Description |
| --- | --- | --- |
| `source` | Yes | URI of the dataset to split across trainers. |
| `partition.strategy` | Yes | `"iid"`, `"stratified"`, `"dirichlet"` or `"shards"`. |
| `partition.seed` | No | Integer `0`..`4294967295`. Overrides `execution.seed` for data splitting only. |
| `partition.alpha` | When `strategy: "dirichlet"` | Positive number controlling class heterogeneity (smaller values produce more uneven splits). |

#### Direct assignments (`datasets.assignments`)

Maps each trainer ID (`site-1`..`site-N` or explicit trainer node name) to its dataset URI. The server and intermediate aggregators receive no training partition.

```json
{
  "datasets": {
    "assignments": {
      "site-1": "dataset://hospital-a",
      "site-2": "artifact://generated-traffic/run-42"
    }
  }
}
```

### Application parameters (`workload.fl.parameters`)

Optional flat map of Job-specific hyperparameters validated against the Job's companion `portfl.json` manifest (for example `num_rounds`, `local_epochs`, `batch_size`, `learning_rate`). Unknown keys are rejected before provisioning. See [Hyperparameters](../integrations/hyperparameters.md).

## Simulated user activity (`workload.ghosts`)

Runs [GHOSTS](../integrations/ghosts.md) clients on explicit VM workstation nodes. Simulated activity is stochastic and not bit-for-bit reproducible across Runs.

| Field under `workload.ghosts` | Required | Description |
| --- | --- | --- |
| `profiles.<name>.activities` | If `timeline` omitted | List of equal-weight handlers (e.g. `["web", "email"]`) or map of `{ "<handler>": <weight> }` (e.g. `"web"`, `"email"`, `"office_docs"`, `"ssh"`, `"smb"`, `"command"`). |
| `profiles.<name>.targets` | No | Map of service labels to a node name or list of node names (resolved to experimental IPs). |
| `profiles.<name>.intensity` | No | `"low"`, `"medium"`, `"high"` or `{ "delay_ms": { "min": <ms>, "max": <ms> } }`. |
| `profiles.<name>.schedule` | No | Active time window `{ "start": "HH:MM", "end": "HH:MM" }`. Omit to run throughout the Run. |
| `profiles.<name>.timeline` | No | URI to a native GHOSTS `timeline.json` instead of generating from `activities` (supports `{{targets.<name>}}` placeholders). |
| `nodes.<node_name>` | Yes | Profile name string, or override object `{ "profile": "<name>", ... }` overriding fields for that workstation. |

## Custom Python scripts (`workload.custom`)

Assigns named Python 3 tasks to explicit nodes. See [Custom Python scripts](../integrations/custom-scripts.md) for the runtime contract and example walkthrough.

| Field under `workload.custom.tasks.<task_name>` | Required | Description |
| --- | --- | --- |
| `script` | Yes | `artifact://` URI pointing to a `.py` script in the Application Library. |
| `node` | Yes | Declared node name in `testbed.nodes`. At most one custom task per node. |
| `parameters` | No | Arbitrary JSON object passed to `/run/portfl/context.json` (`{}` if omitted). Complete string values matching `node://<node_name>` are replaced with that node's verified experimental IP address. |

## Validation errors

| Invalid input | Reason | Fix |
| --- | --- | --- |
| `workload.fl.clients: 4` combined with explicit `testbed.nodes` | Trainer placement is ambiguous | List four declared trainer node names and set `communication.server`, or omit explicit placement. |
| Hierarchical group counts do not sum to `clients` | Unassigned or over-assigned trainers | Ensure group counts equal `clients`, or use an integer aggregator count. |
| `datasets` sets both `source` and `assignments` | Conflicting data binding modes | Choose one mode; include `partition` when using `source`. |
| Hardcoded keys such as `workload.fl.training.rounds` | Training keys belong to the Job manifest | Pass declared settings under `workload.fl.parameters`. |
| Two custom tasks assigned to the same `node` | At most one custom task per node | Move one task to another node or combine into one script. |
| `node://<unknown>` in `workload.custom` parameters | Referenced node does not exist in resolved Variant | Reference a declared node name in `testbed.nodes`. |
