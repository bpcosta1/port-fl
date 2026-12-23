# Variants and complete field summary

!!! warning "Status: Proposal"
    This page defines the proposed `variants` section and summarizes every top-level configuration field in one table.

## `variants`

Each key in `variants` names one runnable configuration. Include a named empty object (`{}`) for the baseline. Every alternative Variant expresses only the fields that differ from the baseline.

```json
{
  "variants": {
    "clients_10": {},
    "clients_50": { "workload": { "fl": { "clients": 50 } } },
    "clients_100": { "workload": { "fl": { "clients": 100 } } }
  }
}
```

### Merge rules

- Each Variant merges **independently** onto the authored baseline using [RFC 7396 JSON Merge Patch](https://datatracker.ietf.org/doc/html/rfc7396). One Variant never feeds into another.
- **Objects** merge recursively field by field.
- **Arrays and scalar values** replace the baseline value wholesale.
- **`null`** removes an inherited key (the resulting resolved document must still satisfy all required fields).
    - Example: if the baseline sets `"outputs": { "pcap": { "subnets": ["servers"] } }`, a Variant with `"outputs": { "pcap": {} }` inherits `["servers"]`, `"outputs": { "pcap": { "subnets": null } }` restores the default (all subnets), and `"outputs": { "pcap": null }` disables PCAP capture.
- **Whole-object replacement exceptions:**
    - Changing `workload.fl.communication.pattern` replaces the entire `communication` object (repeat `server` on explicit testbeds).
    - Switching between `workload.fl.datasets.source` and `workload.fl.datasets.assignments` replaces the entire `datasets` object.
- Variant resolution runs **before** automatic testbed generation so scaling `clients` from 10 to 50 generates a fresh 51-node definition.

## Complete field summary

| Field | Required | Default / Values |
| --- | --- | --- |
| `metadata.name`, `metadata.title` | Yes | Short identifier and display title |
| `metadata.research_question` | No | String |
| `execution.stop_on` | Yes | `"workload_complete"` \| `"max_duration"` |
| `execution.max_duration` | Yes | Positive duration string |
| `execution.seed` | No | `0`..`4294967295` (generated per Run if omitted) |
| `execution.cleanup_between_runs` | No | `"teardown"` (default), `"reset_workloads"` or `"keep"` |
| `testbed.defaults` | No | Shared `runtime`, `environment` and `resources` |
| `testbed.subnets.<name>` | Explicit testbed | `{}` or `{ "cidr": { "address", "mask" } }` |
| `testbed.nodes.<name>.subnet` | Explicit node | Declared subnet name |
| `testbed.nodes.<name>.runtime` | After defaults | `"container"` \| `"vm"` |
| `testbed.nodes.<name>.environment` | If no compatible default | Environment Library identifier |
| `testbed.nodes.<name>.resources` | After defaults | `cpu`, `memory` and `storage` |
| `testbed.links.<name>.from`, `.to` | Explicit link | Distinct declared subnet names (acyclic) |
| `testbed.links.<name>.conditions` | No | `bandwidth`, `latency`, `jitter`, `loss`, `enabled`, `forward`, `reverse` |
| `testbed.links.<name>.schedule[]` | No | Ordered `{ "at", "conditions" }` events before `execution.max_duration` |
| `testbed.client_links` | No | Per-trainer `conditions` and optional `schedule` on generated FL testbeds |
| `testbed.policy.rules[]` | No | Ordered `{ "action", "from", "to", "ports"? }` (default-allow when no rule matches) |
| `workload.fl.job` | FL | Packaged NVFLARE Job `artifact://` URI |
| `workload.fl.clients` | Unless explicit groups list all trainers | Positive count or trainer node names |
| `workload.fl.communication.pattern` | No | `"centralized"` (default) \| `"hierarchical"` |
| `workload.fl.communication.server` | Explicit FL | Root server node name |
| `workload.fl.communication.aggregators` | Hierarchical FL | Count or named groups with `clients` |
| `workload.fl.datasets` | No | `source` + `partition`, or `assignments` |
| `workload.fl.parameters` | No | Job-declared parameters validated against `portfl.json` |
| `workload.ghosts.profiles.<name>` | GHOSTS | `activities` or `timeline`, plus optional `targets`, `intensity`, `schedule` |
| `workload.ghosts.nodes.<name>` | GHOSTS | Profile name or `{ "profile", ... }` override |
| `workload.custom.tasks.<task>` | Custom | `script` (`artifact://`), `node` and optional `parameters` (`node://` IP refs) |
| `outputs.pcap`, `outputs.flows` | No | Packet capture and flow extraction |
| `outputs.metrics` | No | Node resource telemetry |
| `outputs.links` | No | Per-link directional counters |
| `outputs.fl`, `outputs.ghosts`, `outputs.custom` | No | Workload events, metrics, checkpoints, logs and artifacts |
| `variants.<name>` | Yes | `{}` for baseline, partial merge patches for alternatives |
