# Provisioning

## Authoritative configuration

The backend stores structured, versioned testbed and deployment definitions in PostgreSQL. React Flow renders and edits the topology graph. Saving validates the Testbed Definition and preserves its contents. Graph layout serves presentation, while node, interface and link definitions carry infrastructure semantics. Selecting a link exposes its conditions in a dedicated properties panel.

The backend separates domain rules and application use cases from presentation, persistence and integrations. FastAPI handlers hand off long-running operations to orchestration outside the HTTP request lifecycle. Infrastructure and execution remain distinct subsystems with shared deployment identities and a readiness contract.

## Desired-state reconciliation

The infrastructure controller validates resource allocations, topology references, network settings and installation capabilities. Before provisioning, the backend records a stable deployment identity and its resolved desired configuration, including the selected testbed version. Three distinct records support management and diagnosis.

| Record | Contents |
| --- | --- |
| Desired configuration | Declared topology and resource settings, resolved installation bindings and the configuration version to apply |
| Observed infrastructure state | Discovered resources and ownership inventory, attachments, effective settings and last observation |
| Deployment status | Progress, readiness, drift, errors and cleanup outcome derived from reconciliation |

The controller translates the declarative topology into Kubernetes workload and attachment objects and host network resources. It compares desired and observed state and applies only the changes needed to converge. It manages Kubernetes objects through the Kubernetes API, host networking through the Network Agent and environment capacity through the optional host provider. Stable identities and ownership let retries reuse matching resources after partial failures or uncertain responses. Conflicting resources surface as errors. Operations that affect the same deployment coordinate retries, changes and teardown to avoid racing.

Infrastructure readiness covers resource availability, intended attachments, effective network settings and experimental path enforcement. Application orchestration checks runtime compatibility and data availability separately. Teardown removes deployment-owned resources, releases allocations and preserves shared infrastructure, configuration and execution records. Partial cleanup retains the inventory and status needed to retry.

## Recovery during a Run

Record drift and its timing before applying a correction that could affect a Run. Keep the starting snapshot intact. Change authorization and the choice to pause, stop or annotate an affected Run remain open.

## Execution environments

The management host runs the PORT-FL API, database and infrastructure controller. The execution environment runs K3s, the experimental network and participant Pods. These roles can share a host or have independent lifetimes.

**Standalone.** An operator can install PORT-FL and single-node K3s on one existing Linux server or VM. An independently hosted management installation can also target an authorized, reachable execution cluster. Deployment cleanup preserves the operator's hosts.

**DIATEAM.** The infrastructure controller calls HAPI through the DIATEAM provider. Range credentials stay with the controller. Management-host placement is open pending GECAD's access policy.

![Management and execution placement](diagrams/generated/execution-environments.svg)

1. **Acquire one host.** Record the environment request, request a VM through HAPI and retain its provider identity. Bootstrap K3s and the networking stack using the installation's supported mechanism. Verify cluster access, node readiness and experimental networking before offering the environment to Deployments. After an interrupted bootstrap, reconcile the recorded request against range state before retrying or releasing the owned VM.
2. **Add planned workers.** Before a Run, compare requested placement and compute budgets with available capacity. When additional hosts are needed, acquire worker VMs, join them to that environment's K3s server and validate networking on each required path. Kubernetes places the Pods on eligible nodes. Capture actual node assignments and allocations with the Run. Report unmet placement or quota before launching training.
3. **Reuse and retire.** Several Runs can share an environment over its lifetime. Deployment teardown releases its workload and networking resources. On explicit environment retirement, check that no Deployment still depends on it, release owned workers and server, and confirm cleanup. Management services and experiment records survive retirement.

GECAD must confirm HAPI reachability and permissions, supported VM lifecycle operations, quotas, guest bootstrap and allowed management routes. Cross-host data-plane connectivity also needs validation. [Experimental network](experimental-network.md)

## Open decision: management placement and dashboard access

**Pending GECAD confirmation.** Two network paths determine where PORT-FL can run. Researchers open the dashboard on the PORT-FL management installation and use its API through the same web address. Separately, the controller needs authorized routes to HAPI, the guest bootstrap channel and the execution cluster's Kubernetes API.

| Candidate placement | How a researcher opens the dashboard | Operational consequence |
| --- | --- | --- |
| Shared management VM | Open an internal HTTPS URL over an approved campus network or VPN route. | One persistent controller can monitor Runs and finish cleanup after a researcher closes the browser or disconnects. |
| Researcher's workstation | Start a local PORT-FL management installation and open its loopback URL in a browser. | The local backend holds credentials and state. If the workstation sleeps or loses its range connection, observation and cleanup pause until it reconnects. |

A graphical or command-line client pointed at a shared installation still submits requests to that installation. Provisioning directly from a workstation requires a local backend authorized to act on the range.

Ask GECAD which machines and identities may call HAPI, bootstrap guests and reach the K3s API. Separately, ask whether researchers may reach a shared HTTPS dashboard, by which route, and how they should authenticate. Confirm who owns persistent management state and unattended cleanup before choosing the placement.
