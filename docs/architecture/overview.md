# Architecture overview

Researchers use the React and TypeScript web console to edit topologies, request provisioning, configure and run experiments, and review status and results. Installation operators prepare execution environments and configure access, credentials and available capacity. FastAPI exposes those workflows and coordinates the platform's infrastructure and FL execution subsystems.

![System context diagram](diagrams/generated/system-context.svg)

Arrows represent management interactions and dependencies. [Experimental networking](experimental-network.md) shows packet paths.

| Component | Responsibility |
| --- | --- |
| Web console | Edit infrastructure through a topology canvas, component palette and properties panel. Configure FL applications and participant placement separately. Display deployment and execution status. |
| Backend and persistence | Validate and persist versioned Testbed Definitions, desired Deployment configurations, observations, status and experiment records. |
| Infrastructure controller | Validate installation capabilities and reconcile desired Deployments through the Kubernetes API, Network Agent and optional provider boundary. |
| Network Agent | Manage and observe host networking resources, including OVS bridges, veth links and traffic control settings. |
| FL execution orchestration | Bind application roles to provisioned nodes, start and monitor runs, and collect evidence through a framework-independent application boundary. |
| Infrastructure provider | Acquire and retire K3s hosts through HAPI in DIATEAM installations. Provider details are confined to the [provider decision](decisions/003-infrastructure-provider-boundary.md). |

## From intent to a Run

The backend validates the Testbed Definition independently of the FL application. The controller provisions it outside the HTTP request lifecycle and reports readiness. Run orchestration checks the Variant's application requirements and dataset access, binds participant roles to experimental endpoints, and captures the resolved inputs and evidence for the Run. Host network privileges belong to the Network Agent. The researcher works through the web console.

Application packaging, framework compatibility, authentication, evidence retention and reference workloads remain open. See the [FL integration decision](decisions/004-framework-independent-execution.md) and [provisioning lifecycle](provisioning.md).

See [code organization and naming](code-organization.md) for module ownership, dependency direction and contributor conventions.
