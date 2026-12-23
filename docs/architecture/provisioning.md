# Provisioning and lifecycle

!!! note "Status: Planned"
    This page covers the planned provisioning controller, desired-state reconciliation and Standalone/DIATEAM execution environments. For researcher-facing testbed authoring, see [Testbed configuration](../reference/experiment-configuration/testbed.md).

## Authoritative configuration

The Python SDK loads JSON or YAML for the CLI and Python callers and submits canonical JSON through the [public research API](../reference/api.md#planned-public-research-api). The backend stores versioned Testbed Definitions, Experiments, Variants and Deployment records as canonical JSON in PostgreSQL. The web client uses React Flow to display the resolved topology. Saving validates the Testbed Definition and preserves earlier versions. Graph layout serves presentation, while node, runtime, interface, link and isolation definitions carry infrastructure semantics. Selecting a link exposes symmetric or directional conditions in a dedicated properties panel.

The backend separates domain rules and application use cases from presentation, persistence and integrations. FastAPI handlers hand off long-running provisioning and run lifecycle operations to orchestration outside the HTTP request lifecycle. Infrastructure and workload execution remain distinct subsystems linked by shared deployment identities and an explicit readiness contract.

## Desired-state reconciliation and run-oriented lifecycle

PORT-FL is designed around **bounded Runs** rather than open-ended infrastructure management. Provisioning exists to realize a verified environment for a Run, keep observed state aligned with desired configuration, and leave a clean state afterward.

Before provisioning, the infrastructure controller validates resource allocations, topology references, network settings and target execution-environment capabilities (for example, confirming whether `runtime: "vm"` nodes or port mirroring are supported). It then records a stable deployment identity and its resolved desired configuration, including the selected testbed version. Three distinct records support management and diagnosis:

| Record | Contents |
| --- | --- |
| Desired configuration | Declared topology, node runtimes and resource settings, inferred addressing/ACL rules, resolved environment bindings and configuration version |
| Observed infrastructure state | Discovered resources and ownership inventory, attachments, effective network settings and last observation |
| Deployment status | Progress, readiness, drift, errors and cleanup outcome derived from reconciliation |

The controller selects [infrastructure, runtime and network providers](decisions/003-infrastructure-provider-boundary.md) and records which component owns each resource. It compares desired and observed state and applies only the changes needed to converge. Stable identities and ownership let retries reuse matching resources after partial failures or uncertain responses. Conflicting resources surface as errors. Operations affecting the same deployment coordinate retries, changes and teardown to avoid racing.

Between Runs, the Experiment's `execution.cleanup_between_runs` policy (defaulting to **`teardown`** when omitted) controls deployment reuse:

- **`teardown` (default):** Release all deployment-owned compute and networking resources after artifact collection so each Run provisions fresh infrastructure.
- **`reset_workloads`:** Retain compatible infrastructure while stopping workloads through the runtime provider, clearing ephemeral workload state and re-verifying initial network conditions before the next Run.
- **`keep`:** Retain the Deployment for inspection after a Run completes (explicit teardown releases resources later).

Infrastructure readiness covers resource availability, intended attachments, effective network settings, inferred ACL enforcement and experimental path verification. Workload orchestration checks runtime compatibility, data mounts and node context injection separately. Teardown removes deployment-owned resources, releases allocations and preserves shared infrastructure, configuration, published artifacts and Run records.

## Capacity and placement

Plan capacity after resolving the Variant and before starting workloads. Account for the server, trainers, intermediate aggregators, network components, observers and cluster overhead. Check that each node fits an eligible host as well as checking total capacity.

For example, the [50-client Variant](../examples/client-scaling/experiment.json) requests 2 CPUs and 4 GiB of memory per node. Its 50 trainers and one server require **102 CPUs and 204 GiB** before overhead. The same JSON can lead to different provisioning steps:

- **Standalone** reports any shortfall on the existing host and blocks launch.
- **DIATEAM containers** can add worker VMs to an existing cluster within quota. A larger client count does not imply one new VM per client.

If capacity cannot be secured, report the unmet requirement. Never reduce the client count or resource budgets to make the Experiment fit. Before starting, record the actual host inventory, node placement and verified network paths. Flag placement differences when comparing Variants.

## Recovery during a Run

PORT-FL does not automatically add, remove or resize hosts during a Run. A worker failure or a Pod moving to another host can still change experimental conditions. Record the affected nodes, time and observed paths.

Record drift and its timing before applying any correction that could affect an active Run. Keep the starting snapshot intact. Change authorization and the choice to pause, stop or annotate an affected Run remain open.

## Execution environments

The management host runs the PORT-FL API, database, infrastructure controller and run orchestrator. Execution environments host the experimental nodes and networks. [ADR-003](decisions/003-infrastructure-provider-boundary.md) defines two installation modes, **Standalone** and **DIATEAM**. The distinction is who provisions the infrastructure. An operator can supply a Linux VM inside the cyber range for Standalone. In DIATEAM mode, PORT-FL calls HAPI to acquire and release range resources.

### Capability matrix

These are design targets. Each installation must verify its actual capabilities before accepting a Run. The two DIATEAM columns describe choices within **one installation**. Each Deployment uses a single runtime for all experimental nodes.

| Capability | Standalone · containers | DIATEAM · containers | DIATEAM · VMs |
| --- | --- | --- | --- |
| Experimental node | K3s Pod | K3s Pod | Dedicated range VM |
| Host provisioning | Operator supplies one Linux host | HAPI supplies reusable K3s VMs | HAPI creates one VM per node |
| Capacity before launch | Must fit on the host | Add workers within quota | Check templates and quota |
| Experimental network | Clabernetes candidate | Same candidate across K3s hosts | Range networks via HAPI |
| Directional delay, jitter, rate and loss | Validate on one host | Also validate across hosts | Confirm HAPI controls |
| Scheduled changes during a Run | Proposed | Proposed | Confirm live updates |
| Traffic isolation | Verify local paths | Also verify cross-host paths | Confirm policy controls |
| Packet capture and mirroring | Test capture scope | Also test cross-host coverage | Confirm capture access |
| Deployment teardown | Keep the cluster | Keep reusable hosts | Release owned VMs and networks |

For example, the [benign traffic capture study](../guide/examples/capture-traffic.md) needs VM templates, network policy and packet capture; VM access alone is insufficient. The [federated intrusion detection study](../guide/examples/train-nids.md) can then use the published dataset on either container setup. On DIATEAM, its four trainers and one server can share a single K3s host VM if they fit.

Before provisioning, check the resolved Variant against the selected column and the installation's verified capabilities. If a required feature is unavailable or unverified, identify it for the researcher and block launch. For example, a scheduled bandwidth change requires live updates even when a fixed bandwidth limit is available.

![Management and execution placement](diagrams/generated/execution-environments.svg)

### Standalone (container-only)

An operator supplies a single Linux server or VM, installs K3s and configures the container networking integration. The management services can share the host or reach the cluster remotely. The installation advertises `runtimes: ["container"]` and `mixed_runtimes: false`. Teardown releases Deployment resources and preserves the operator's host and cluster.

### DIATEAM Cyber Range

The DIATEAM installation targets `runtimes: ["container", "vm"]` and `mixed_runtimes: false`. Keep HAPI credentials inside the provider integration. Researchers choose a runtime for experimental nodes without specifying host VMs, worker counts or provider credentials.

#### Container Deployments

1. **Prepare the cluster.** Reuse an authorized K3s environment or request a Linux server VM through HAPI. Bootstrap K3s and the same networking integration used by Standalone.
2. **Expand if needed.** Compare the placement plan with available capacity. Request the missing worker VMs through HAPI, bootstrap them and join them to the cluster. Track each allocation so a retry can resume after a partial failure.
3. **Verify readiness.** Check worker readiness and host connectivity. Use the shared container providers to realize the topology and [verify the experimental paths](experimental-network.md#multi-host-placement-k3s) before starting workloads.
4. **Separate cleanup from retirement.** Deployment teardown removes its topology and workloads. Between Runs the operator can reuse the cluster or release idle workers after checking dependencies. Retire the environment only when no Deployment depends on it. Release owned host VMs and retain Run records.

#### VM Deployments

The infrastructure provider obtains a dedicated VM from the pinned template for each node. The DIATEAM network provider connects these VMs to the requested range networks. The runtime provider uses authorized guest bootstrap and execution channels to stage context and inputs, start workloads and collect artifacts. Teardown releases Deployment-owned VMs and networks. This path is independent of the container cluster.

### Pending GECAD confirmations

- **Range access.** Which identities can use HAPI to acquire, inspect and release VMs? Which templates, quotas, snapshot operations and guest bootstrap channels are available?
- **Container hosts.** Can the hosts run the required networking components with the necessary privileges? Which traffic may pass between worker VMs? Does host provisioning meet the intended cyber range integration goals?
- **VM networks.** Which routes, isolation rules, link conditions, live changes, traffic mirroring and capture operations can PORT-FL control and verify through HAPI?

## Open decision: management placement and dashboard access

**Pending GECAD confirmation.** Two network paths determine where PORT-FL can run. Researchers open the dashboard on the PORT-FL management installation and use its API/CLI against the same address. Separately, the controller needs authorized routes to HAPI, guest bootstrap channels and the execution cluster's Kubernetes API.

| Candidate placement | How a researcher opens the dashboard | Operational consequence |
| --- | --- | --- |
| Shared management VM | Open an internal HTTPS URL over an approved campus network or VPN route. | One persistent controller can monitor bounded Runs, collect artifacts and finish cleanup after a researcher closes the browser or disconnects. |
| Researcher's workstation | Start a local PORT-FL management installation and open its loopback URL in a browser. | The local backend holds credentials and state. If the workstation sleeps or loses its range connection, observation and cleanup pause until it reconnects. |

A graphical or command-line client pointed at a shared installation still submits requests to that installation. Provisioning directly from a workstation requires a local backend authorized to act on the range.

Ask GECAD which machines and identities may call HAPI, bootstrap guests and reach the K3s API. Separately, ask whether researchers may reach a shared HTTPS dashboard, by which route, and how they should authenticate. Confirm who owns persistent management state and unattended cleanup before choosing the placement.
