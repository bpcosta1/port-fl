# Experiment resolution

!!! warning "Status: Proposal"
    This page specifies the proposed internal resolution algorithms, invariants and runtime contracts that turn researcher-authored Experiment files into concrete Testbed Definitions, Deployments and Runs. For authoring syntax, field tables and defaults, see [Experiment configuration](../reference/experiment-configuration/index.md).

## Authoring format normalization

The planned CLI and Python SDK share one loader for [JSON and YAML](../reference/experiment-configuration/index.md#json-and-yaml). It reads one Experiment per file, rejects duplicate keys and values that cannot be represented in JSON, and sends a JSON object to the REST API. The backend validates and resolves that object regardless of source format. Stored definitions and Run snapshots use canonical JSON.

## Baseline and Variant resolution

When a researcher previews or launches a Variant, the backend executes the following deterministic pipeline before any infrastructure call:

1. **Apply Variant overrides.** Merge the selected Variant onto a fresh copy of the authored baseline using [RFC 7396 JSON Merge Patch](https://datatracker.ietf.org/doc/html/rfc7396). Never mutate the baseline or chain one Variant onto another. Apply two whole-object replacement exceptions:
    - Changing `workload.fl.communication.pattern` replaces the entire `communication` object.
    - Switching between `workload.fl.datasets.source` and `workload.fl.datasets.assignments` replaces the entire `datasets` object.
2. **Apply defaults and validate scalars.** Default `execution.cleanup_between_runs` to `"teardown"` if omitted and `workload.fl.communication.pattern` to `"centralized"` if omitted. Reject invalid durations, missing required fields or unsupported enum values.
3. **Resolve logical participants.** Verify that `workload.fl.clients` counts trainers only, validate hierarchical group membership and sums, verify dataset coverage and validate `workload.fl.job` metadata (`meta.json` and optional `portfl.json`).
4. **Resolve the Testbed Definition.**
    - For an FL-only workload with no explicit `subnets`/`nodes`/`links`, generate a fresh Testbed Definition (default `runtime: "container"`, one subnet, `fl-server`, `site-1`..`site-N`, plus intermediate aggregators), compiling optional `testbed.client_links` into independent per-trainer access links.
    - For explicit testbeds, apply `testbed.defaults` recursively to each node (including nested `resources` fields) and bind workload roles to declared nodes.
    - Reject ambiguous combinations (client count with explicit nodes, `client_links` with explicit subnets/nodes/links, or mixed runtimes within one Deployment).
5. **Resolve networking and outputs.** Derive internal interfaces, switches, private addresses, routes and firewall ACLs (default-allow when no rule matches in `testbed.policy.rules`; explicit trailing deny-all required for default-deny). Validate acyclic subnet links, directional conditions, strictly ordered positive `schedule` offsets `< execution.max_duration`, and output selectors (`pcap`, `flows`, `metrics`, `links`). Check verified capabilities of the target execution environment.
6. **Compute diff and pin.** Diff the resolved Variant against the resolved baseline, flag changes to node counts, compute budgets, link conditions/schedules, partitions and Job versions, and pin the resolved snapshot for the Run.

Overrides always resolve **before** testbed generation so scaling `clients` from 10 to 50 generates a fresh 51-node definition with no carryover from earlier Variants.

## Seed resolution

Resolve seeds after merging the Variant:

- If `execution.seed` is present (including `0`), pin it as the Run seed.
- If omitted, generate one 32-bit unsigned integer (`0`..`4294967295`) once per Run before dataset partitioning and persist it so retries of the same Run reuse it. Fresh Runs with no explicit seed draw a new value.
- For dataset partitioning, use `workload.fl.datasets.partition.seed` if present, otherwise fall back to the Run seed. `partition.seed` never replaces the Run seed injected into `/run/portfl/context.json`.
- Record effective seeds, their origin (authored vs. generated) and whether each component confirmed consuming them (marking unconfirmed consumption as unknown).

## Compute runtime resolution

| Runtime | Target execution environment | Software artifact |
| --- | --- | --- |
| `container` | K3s Pods using the shared [container networking design](experimental-network.md#container-node-ownership) in Standalone and DIATEAM | Container image (pinned by digest) |
| `vm` | Dedicated VMs in DIATEAM through HAPI | VM template (pinned by version) |

Environment precedence for FL nodes: node `environment` -> `testbed.defaults.environment` -> Job `portfl.json` `environment` -> compatible Environment Library default. Fail validation before provisioning if no compatible environment or runtime exists on the target installation. K3s host VMs are cluster capacity, not experimental participants.

## Network link and schedule compilation

Keep provider specifics (Clabernetes, Kubernetes, HAPI) out of Experiment JSON by compiling both `testbed.links` and `testbed.client_links` into one internal link graph:

1. **Topology scope:** Multi-subnet testbeds with `links` omitted receive unconstrained inter-subnet routing subject to `testbed.policy`. `"links": {}` isolates subnets. Explicit `links` permit only declared paths and reject unknown subnets, self-links, parallel links and cycles.
2. **Client link expansion:** On generated FL-only testbeds, expand `testbed.client_links` into one independent access link per trainer (`forward`: trainer -> server/aggregator, `reverse`: server/aggregator -> trainer), keeping server and aggregators unconstrained.
3. **Directional condition merging and schedule validation:** Merge shared fields in `conditions` with optional `forward`/`reverse` overrides. Validate chronological, strictly increasing positive `at` offsets `< execution.max_duration` and apply updates cumulatively from workload start.
4. **Reset and evidence:** Reset all links to initial `conditions` before every Run (including reused Deployments under `reset_workloads` or `keep`). `enabled: false` disconnects experimental traffic only while preserving management connectivity. Persist requested and actual schedule timestamps plus unexecuted events in the basic Run record.

## Node execution and evidence contract

Containers receive volume/ConfigMap mounts and VMs receive equivalent files via guest bootstrap at identical paths:

| Path | Responsibility |
| --- | --- |
| `/run/portfl/context.json` | Read-only Run, Experiment, Variant, node and task identities, role, seed, resolved experimental endpoints, input/output paths and validated workload parameters. |
| `/data/input/` | Assigned source artifact or trainer partition (hash pinned per trainer). |
| `/run/portfl/output/events.jsonl` | Optional newline-delimited timestamped workload events (`round_start`, `round_end`, `evaluation`, etc.). |
| `/run/portfl/output/artifacts/` | Output artifacts such as checkpoints or custom script files retained before cleanup. |

### Run evidence lifecycle

1. **Pre-provision validation:** Resolve every output selector against final nodes, subnets and links; reject unknown names, mismatched workload modules, quota overruns and unsupported collectors.
2. **Collection:** Start observers before launching workloads. Record units, source node/link and capture point. Collect `outputs.links` per direction where supported.
3. **Partial loss accounting:** Enforce `pcap.max_size` on packet writes only (marking PCAP `partial` without stopping `flows`). Pin extractor version, timeouts, schema, units and row counts.
4. **Finalization before cleanup:** Index every requested output with its [collection status](../guide/interpreting-results.md#check-collection-status-first), coverage, gaps, sizes and checksums. Preserve valid evidence from interrupted Runs, exclude credentials/startup kits, and keep Run artifacts distinct from manually published Dataset Library versions.

## Custom Python tasks

1. Require at least one task under `workload.custom.tasks` when `custom` is present, at most one task per declared node, and accessible `.py` artifacts (pinning content hashes).
2. Recursively inspect `parameters` values (objects and arrays) and validate every complete `node://<node_name>` string against resolved nodes, reporting the failing parameter path on error.
3. Stage the script read-only, substitute each `node://` reference with the verified experimental IP address in a copy of `parameters` (preserving keys, order and non-matching strings), and retain both authored and resolved parameters with the Run.
4. Launch all custom tasks once nodes and observers are ready. Under `workload_complete`, wait for `workload.fl` if present, otherwise wait for all custom tasks to exit `0`. Under `max_duration`, keep observing until deadline even if scripts finish earlier. Any non-zero exit fails the Run; distinguish platform-initiated termination at Run end from task failure.

## Distributed NVFLARE execution

1. Validate `meta.json` (`deploy_map`, `min_clients`, `mandatory_clients`, `resource_spec`) and optional `portfl.json` (`supported_patterns`, `parameters`) against resolved participants and merged hyperparameters before allocating infrastructure.
2. Preserve the mapping between stable PORT-FL node IDs and NVFLARE site identities. Distinguish parent-client aggregation (implemented by Job code) from message relays.
3. Generate the NVFLARE project configuration and participant startup kits privately via [NVFLARE provisioning](https://nvflare.readthedocs.io/en/main/programming_guide/provisioning_system.html). Keep Job administration on the management path and exclude credentials from Experiment JSON and collected Run evidence.
4. Stage `/data/input/` and `/run/portfl/context.json`, start server and participants, verify site registration and experimental reachability, submit the pinned Job, collect requested outputs and apply `execution.cleanup_between_runs`.

## Reference examples

All active specifications live under `docs/examples/` and are validated by `scripts/check_docs.py`:

| Example | Study walkthrough |
| --- | --- |
| [centralized/experiment.json](../examples/centralized/experiment.json) | [Your first experiment](../getting-started/first-experiment.md) |
| [client-scaling/experiment.json](../examples/client-scaling/experiment.json) | [Client scaling](../guide/examples/client-scaling.md) |
| [hierarchical-aggregation/experiment.json](../examples/hierarchical-aggregation/experiment.json) | [Hierarchical aggregation](../guide/examples/hierarchical-aggregation.md) |
| [network-conditions/experiment.json](../examples/network-conditions/experiment.json) | [Network impairments](../guide/examples/network-impairments.md) |
| [enterprise-network/experiment.json](../examples/enterprise-network/experiment.json) | [Enterprise network](../guide/examples/enterprise-network.md) |
| [intrusion-detection/capture.json](../examples/intrusion-detection/capture.json) | [Capturing benign traffic](../guide/examples/capture-traffic.md) |
| [intrusion-detection/training.json](../examples/intrusion-detection/training.json) | [Federated intrusion detection](../guide/examples/train-nids.md) |
