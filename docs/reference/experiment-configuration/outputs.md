# Outputs

!!! warning "Status: Proposal"
    This page defines the proposed `outputs` section. See [Interpreting results](../../guide/interpreting-results.md) for how to evaluate collection statuses.

Every Run records a **basic Run record** even when `outputs` is omitted. The basic record captures Run and Variant IDs, start/end timestamps, stop reason, exit status, resolved configuration, effective seeds, software/image digests, dataset and partition hashes, configured link conditions, applied or unexecuted schedule events, observed drift and an inventory of saved files with checksums.

Use `outputs` to request additional captures, telemetry and artifacts:

- **Omit a category** to skip collecting it.
- **Pass `{}`** to enable that category with all default settings.
- **Specify individual fields** to override defaults.

## Network captures (`outputs.pcap` and `outputs.flows`)

`pcap` saves raw packets; `flows` summarizes network connections. They are independent: requesting `flows` alone does not save PCAP files.

| Field under `outputs` | Type | Default when enabled | Description |
| --- | --- | --- | --- |
| `pcap.subnets` | Nonempty list of subnet names | All experimental subnets | Subnets to capture packets on. |
| `pcap.snaplen` | Positive integer | Full packet | Maximum bytes saved per packet (for example `128`). |
| `pcap.max_size` | Positive size string | Run capture quota | Total storage limit across all PCAP files (for example `"2Gi"`). |
| `flows.subnets` | Nonempty list of subnet names | All experimental subnets | Subnets to observe for flow extraction. |
| `flows.format` | `"parquet"` \| `"csv"` | `"parquet"` | Output table format. |
| `flows.active_timeout` | Positive duration | `"60s"` | Split an ongoing flow into a new record after this duration. |
| `flows.idle_timeout` | Positive duration | `"15s"` | Close a flow record after this duration without traffic. |

Reaching `pcap.max_size` stops packet writing and marks PCAP collection `partial`; flow extraction continues for the full window. Flow extractors preserve the capture point per record so connections observed across multiple subnets remain distinguishable.

## Node metrics (`outputs.metrics`)

Samples infrastructure metrics on experimental machines. (Model training metrics are collected separately under `outputs.fl.metrics`.)

| Field under `outputs.metrics` | Type | Default when enabled | Description |
| --- | --- | --- | --- |
| `nodes` | Nonempty list of resolved node names | All experimental nodes | Nodes to monitor. |
| `interval` | Positive duration | `"5s"` | Sampling interval. |
| `collect` | Nonempty list of categories | `["cpu", "memory", "network"]` | Categories to sample: `"cpu"`, `"memory"`, `"disk"`, `"network"` (experimental interfaces only, excluding management traffic) and `"gpu"` (where supported). |

## Link measurements (`outputs.links`)

Samples per-direction traffic counters (`forward` and `reverse` where supported) on named experimental links. Configured conditions and schedule timestamps are always saved in the basic Run record even when `outputs.links` is omitted.

| Field under `outputs.links` | Type | Default when enabled | Description |
| --- | --- | --- | --- |
| `names` | Nonempty list of resolved link names | All resolved links | Links to monitor. |
| `interval` | Positive duration | `"5s"` | Sampling interval. |
| `collect` | Nonempty list of counters | `["throughput", "bytes", "packets", "drops"]` | Counter categories to collect. |

## Workload results (`outputs.fl`, `outputs.ghosts`, `outputs.custom`)

Enable a workload output category only when the corresponding module exists in `workload`. These flags control retention of outputs produced by the workload; they cannot make an application emit metrics or checkpoints it does not produce.

| Field under `outputs` | Type | Default when enabled | What it retains |
| --- | --- | --- | --- |
| `fl.events` | Boolean | `true` | Timestamped events from `/run/portfl/output/events.jsonl`. |
| `fl.metrics` | Boolean | `true` | Reported learning scores (loss, accuracy, etc.) with round and source. |
| `fl.checkpoints` | `"none"` \| `"final"` \| `"all"` | `"final"` | Model checkpoints exported by the Job. |
| `fl.logs` | Boolean | `true` | Server and trainer logs. |
| `ghosts.activities` | Boolean | `true` | Simulated user action records per workstation. |
| `ghosts.logs` | Boolean | `true` | GHOSTS client logs. |
| `custom.logs` | Boolean | `true` | Standard output and error from each Python task. |
| `custom.artifacts` | Boolean | `true` | Files written by each task under `/run/portfl/output/artifacts/`. |

## Validation errors

| Invalid input | Reason | Fix |
| --- | --- | --- |
| `outputs.fl` without `workload.fl` (or `ghosts` / `custom` without their module) | No matching workload module to observe | Remove the output category or add the matching workload module. |
| `outputs.metrics.nodes` names an unknown node | Collector cannot bind to a nonexistent node | Use resolved node names or omit `nodes` for all nodes. |
| `outputs.pcap.subnets` or `outputs.flows.subnets` names an unknown subnet | Capture point cannot be resolved | Use declared subnet names or omit `subnets` for all subnets. |
| `outputs.links` when no links exist or `names` contains an unknown link | Target link does not exist | Declare `testbed.links` or `testbed.client_links` and match resolved names, or omit `names`. |
