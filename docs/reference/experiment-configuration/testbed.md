# Testbed

!!! warning "Status: Proposal"
    This page defines the proposed `testbed` section. See [Provisioning and lifecycle](../../architecture/provisioning.md) for how Standalone and DIATEAM installations satisfy these requirements.

Every resolved Variant produces a concrete Testbed Definition. You can let PORT-FL generate one for FL-only studies or declare subnets, nodes, links and firewall rules explicitly.

| Authoring mode | What to supply under `testbed` | Allowed workloads |
| --- | --- | --- |
| **Generated (default containers)** | Omit `testbed` completely; set `workload.fl.clients` to a count. | `workload.fl` only |
| **Generated (custom defaults / per-client links)** | `testbed.defaults` and optional `testbed.client_links`; set `workload.fl.clients` to a count. | `workload.fl` only |
| **Explicit topology** | `testbed.subnets` and `testbed.nodes`, plus optional `defaults`, `links` and `policy`. | Any combination of `fl`, `ghosts` and `custom` |

### Boundary with the internal domain model

The [conceptual domain model](../../architecture/domain-model.md) models low-level network entities including node interfaces, virtual switches and optional traffic mirroring. In the initial authoring format, PORT-FL infers interfaces, switches, gateways and routes automatically from `subnets` and `links`. Explicit interface declarations, switch objects, cyclic/redundant routing, port mirroring, FL round-triggered network changes and extra impairments (`corruption`, `duplication`, `reordering`, `queue_size`, `mtu`) are deferred to future schema versions.

## Defaults

`testbed.defaults` provides shared compute settings inherited by generated or explicit nodes.

```json
{
  "testbed": {
    "defaults": {
      "runtime": "vm",
      "environment": "nvflare-pytorch:1.0.0",
      "resources": { "cpu": 2, "memory": "4Gi", "storage": "30Gi" }
    }
  }
}
```

| Field | Type | Description |
| --- | --- | --- |
| `runtime` | `"container"` \| `"vm"` | Execution runtime for experimental nodes. All nodes in a single Deployment must share one runtime (`mixed_runtimes: false`). Generated testbeds default to `"container"`. |
| `environment` | String | Software setup in the Environment Library (for example `"nvflare-pytorch:1.0.0"`). For FL nodes, PORT-FL checks node `environment`, then `testbed.defaults.environment`, then the Job's recommended `environment` in `portfl.json`, then a compatible library default. |
| `resources.cpu` | Number | Virtual CPUs per node (for example `2`). |
| `resources.memory` | Size string | Memory allocation per node (for example `"4Gi"`). |
| `resources.storage` | Size string | Storage allocation per node (for example `"20Gi"`). |

## Subnets and nodes

### `testbed.subnets`

Each key names an experimental subnet. Use `{}` for automatic CIDR allocation or specify `cidr.address` and `cidr.mask`.

```json
{
  "testbed": {
    "subnets": {
      "campus": { "cidr": { "address": "192.168.10.0", "mask": 24 } },
      "remote": {}
    }
  }
}
```

### `testbed.nodes`

Each key names a machine and assigns it to a declared `subnet`. Node fields override `testbed.defaults` recursively, including individual keys inside `resources` (overriding only `resources.memory` preserves default `cpu` and `storage`).

```json
{
  "testbed": {
    "defaults": {
      "runtime": "vm",
      "environment": "nvflare-pytorch:1.0.0",
      "resources": { "cpu": 2, "memory": "4Gi", "storage": "20Gi" }
    },
    "subnets": { "campus": {} },
    "nodes": {
      "root_agg": { "subnet": "campus" },
      "trainer_1": { "subnet": "campus", "resources": { "memory": "8Gi" } },
      "trainer_2": { "subnet": "campus" }
    }
  }
}
```

Each resolved node must have a runtime, a compatible environment and a complete resource budget. Service VMs whose software is already baked into their template (such as `mail1`) need only a node entry.

## Network links

`testbed.links` defines named links between distinct declared subnets (`from` and `to`). All nodes placed on a subnet share its outgoing link and compete for its configured capacity.

```json
{
  "testbed": {
    "links": {
      "campus_uplink": {
        "from": "campus",
        "to": "datacenter",
        "conditions": {
          "bandwidth": "10Mbps",
          "latency": "30ms",
          "jitter": "5ms",
          "loss": 0.01
        }
      }
    }
  }
}
```

### Link conditions

All fields inside `conditions` are optional:

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `bandwidth` | Rate string (e.g. `"10Mbps"`, `"1Gbps"`) | Unconstrained | Maximum transmission rate per direction. |
| `latency` | Duration string (e.g. `"30ms"`) | `0` | Additional one-way delay (adds roughly `2x` to round-trip time when symmetric). |
| `jitter` | Duration string (e.g. `"5ms"`) | `0` | Variation in one-way delay. |
| `loss` | Number (`0` to `1`) | `0` | Packet loss probability (`0.01` = 1%). |
| `enabled` | Boolean | `true` | `false` disconnects experimental traffic on this link while preserving node execution and management connectivity. |
| `forward` | Partial conditions object | Inherits top-level `conditions` | Overrides applied in the `from -> to` direction. |
| `reverse` | Partial conditions object | Inherits top-level `conditions` | Overrides applied in the `to -> from` direction. |

```json
{
  "home_connection": {
    "from": "home",
    "to": "datacenter",
    "conditions": {
      "latency": "20ms",
      "jitter": "3ms",
      "forward": { "bandwidth": "10Mbps", "loss": 0.01 },
      "reverse": { "bandwidth": "100Mbps", "loss": 0.001 }
    }
  }
}
```

### Dynamic schedules

Optional `schedule` arrays change link conditions during a Run. Each entry specifies `at` (a positive duration measured from workload start, after readiness checks) and a partial `conditions` object.

- Changes are **cumulative**: omitted fields keep their previous effective value (for example, re-enabling a link after an outage resumes the conditions active immediately before the outage).
- Entries must be strictly ordered with distinct positive timestamps occurring before `execution.max_duration`.
- Every Run resets all links to their initial `conditions` before starting, even when reusing infrastructure (`reset_workloads` or `keep`).
- Basic Run evidence records requested and actual application timestamps plus any unexecuted events if the workload finishes early.

### Omitting `links` and topology rules

| Configuration | Behavior |
| --- | --- |
| `testbed` omitted | Generate one experimental subnet for FL. |
| Single subnet, no `links` | All nodes share that subnet. |
| Multiple subnets, `links` omitted | Unconstrained inter-subnet routing subject to `testbed.policy`. |
| Explicit `links` map | Only declared connections and paths traversing them exist. |
| `"links": {}` | Subnets are isolated from one another. |

Explicit link topologies must be **acyclic** (trees, stars or chains) so every connected pair of subnets has a unique path. Self-links (`from == to`) and duplicate parallel links between the same subnet pair are rejected. Multi-hop traffic through a shared hub subnet routes automatically when permitted by `testbed.policy`.

## Automatic client links

On generated FL-only testbeds (`workload.fl.clients` is a count and `subnets`, `nodes` and `links` are omitted), optional `testbed.client_links` accepts `conditions` and optional `schedule` and generates one **independent** access link per trainer (`site-1`..`site-N`):

- `forward` is trainer -> server/aggregator (upload); `reverse` is server/aggregator -> trainer (download).
- The server and any intermediate aggregators remain unconstrained.
- Cannot be combined with explicit `subnets`, `nodes` or `links`.
- Use `testbed.links` with a declared subnet whenever multiple trainers must share a single bottleneck link.

## Communication policy

`testbed.policy.rules` defines ordered firewall rules evaluated top-to-bottom. **The first matching rule applies.**

| Field | Required | Type | Description |
| --- | --- | --- | --- |
| `action` | Yes | `"allow"` \| `"deny"` | Action for matching experimental traffic. |
| `from` | Yes | Node name, subnet name, list of names or `"any"` | Traffic source. |
| `to` | Yes | Node name, subnet name, list of names or `"any"` | Traffic destination. |
| `ports` | No | List of integer destination port numbers | Destination port filter (e.g. `[443]`). Omit to match all ports. |

### Default policy behavior when no rule matches

- If `testbed.policy` is omitted, all experimental traffic permitted by the resolved link topology is **allowed**.
- If `testbed.policy.rules` is present and **no rule matches** a flow, the fallback is **allow** (default-allow).
- To enforce **default-deny**, place a catch-all deny rule at the end of `rules`:

```json
{ "action": "deny", "from": "any", "to": "any" }
```

PORT-FL infers the peer connections required by the resolved NVFLARE topology and warns before launch if explicit policy rules block required FL traffic.

## Validation errors

| Invalid input | Reason | Fix |
| --- | --- | --- |
| Mixing `runtime: "vm"` and `runtime: "container"` in one Deployment | `mixed_runtimes: false` per Deployment | Use one runtime across all nodes, or split into two Experiments linked by a dataset. |
| `testbed.client_links` alongside explicit `subnets`, `nodes` or `links` | Generated per-client links conflict with explicit topologies | Use `client_links` only on generated FL testbeds, or declare `links` between subnets. |
| `testbed.links` with cycle, self-link, parallel link or unknown subnet | Explicit topologies must be acyclic over declared subnets | Connect distinct declared subnets in a tree, star or chain. |
| `schedule` event `at` unsorted, duplicated, `<= 0` or `>= execution.max_duration` | Scheduled events must fire once chronologically within the Run | Sort strictly increasing positive `at` offsets before `execution.max_duration`. |
