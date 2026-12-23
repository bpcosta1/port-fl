# Requirements

!!! info "Status: Available (Local authentication and access) / Planned (Researcher workflow and system constraints)"
    Local account authentication, user settings and operator user administration are **Available** today. The researcher experiment workflow and system constraints below are **Planned**.

This page defines the observable capabilities PORT-FL aims to deliver. Use it to decide whether a proposed change belongs in scope and what a researcher or operator should be able to verify. See [Your first experiment](../getting-started/first-experiment.md) for the researcher walkthrough, [Experiment configuration](../reference/experiment-configuration/index.md) for the canonical JSON structure, [Experiment resolution](experiment-resolution.md) for resolution semantics and [System overview](overview.md) for how components collaborate.

## Local authentication and access *(Available)*

- Users sign in with a local email address and password. The API issues a JWT access token and checks that the account is active before granting authenticated access.
- Researchers (`is_superuser=false`) use the research console and manage their own account settings. Account administration requires an operator (`is_superuser=true`).
- Operators create and manage researcher accounts and can set a new password from **Admin -> Users -> Edit User**. Shared installations default to operator-provisioned accounts. Set `ALLOW_OPEN_REGISTRATION=true` to allow visitors to self-register as researchers.
- SMTP is optional. When SMTP is configured, researchers can request a password recovery link. Otherwise, the console directs them to their operator for a password reset.

See [Accessing the platform](../getting-started/accessing-the-platform.md) for user-facing instructions.

## Researcher workflow *(Planned)*

The [planned interfaces](decisions/005-researcher-interfaces.md) support a shared workflow. The CLI must support noninteractive use with machine-readable output and exit codes. The agent skill guides agents through the CLI. The CLI uses the Python SDK, which also lets researchers automate the workflow from scripts and notebooks. Authorized programs can use the documented REST API directly. The web client focuses on visual review, monitoring, results and administration.

1. **Define the Experiment.** Write a [JSON or YAML file](../reference/experiment-configuration/index.md#json-and-yaml) and validate it through the CLI or SDK. Equivalent files must produce the same validation results and resolved Variants for the same inputs. Name the research question, target outcomes, run bounds (`max_duration`, stop condition), cleanup policy between runs (default `teardown`), and baseline defaults.
2. **Configure the workload.** Select one or more modules:
    - **Federated learning** uses a packaged NVFLARE Job under `workload.fl`. Choose centralized training or a compatible hierarchical workflow, validate application parameters against the [Job manifest](../reference/integrations/hyperparameters.md), retain the effective settings and optionally partition a dataset or bind inputs per trainer. FL-only studies can request a generated testbed by client count.
    - **Mixed and non-FL studies** use explicit nodes. Combine services, GHOSTS or custom scripts with optional FL training. Request capture or flow extraction through `outputs`.
3. **Design the comparison.** Define alternative Variants as overrides over the baseline (single-variant Experiments are valid for bounded dataset generation). Review the resolved differences before launch and flag differences outside the intended factors.
4. **Review the testbed.** Preview resolved node placement and network paths in the web client before allocating resources. Configure compute runtimes (`container` or `vm`), CPU, memory, storage, switches, directional link profiles (delay, jitter, rate, loss), optional port mirroring, and high-level connectivity/isolation rules from which IPs, routes and ACLs are inferred.
5. **Provision and run.** The researcher selects a Variant and starts one Run. Validate the target environment's runtime and networking capabilities, reconcile the testbed, and verify readiness. Execute until completion or timeout, collect event-aligned telemetry and artifacts, and apply the configured cleanup or workload-reset policy.
6. **Compare and reproduce.** Review status, events, logs, round- or phase-aligned infrastructure and workload metrics, and output artifacts against the chosen outcomes. Inspect the pinned effective configuration for each Run and recreate its infrastructure from the pinned definition. Retry failed provisioning, reuse compatible Deployments when permitted by the cleanup policy, and tear them down independently of Run records.

## System constraints *(Planned)*

| ID | Observable requirement |
| --- | --- |
| S1 | **Standalone mode** runs container experiments on a single operator-supplied Linux host with K3s and Helm-packaged services. Reject VM nodes and report capacity shortfalls before launch. |
| S2 | **DIATEAM mode** uses HAPI to provision reusable K3s hosts or dedicated experimental VMs. For containers, add workers as needed within quota before launch and use the same runtime and network providers as Standalone. For VM nodes, use range networking. Reject mixed runtimes within a Deployment. |
| S3 | Preserve desired configuration, observations and status separately. Manage bounded run lifecycles with explicit cleanup/reset policies, retry idempotently and clean up owned resources while retaining shared infrastructure and Run records. |
| S4 | Infer experimental addressing and isolation ACLs from declared links and connectivity rules. Enforce declared experimental paths for workload and synthetic traffic while preserving separate management connectivity. |
| S5 | Pin effective resolved inputs, dataset/partition hashes, versioned artifacts and event-aligned infrastructure/workload evidence to each Run. Surface changes and drift that affect an active trial. |
| S6 | Provision infrastructure independently of workload type. Keep learning algorithms, traffic generators and sensors behind a uniform node execution and observability contract so new workload modules and FL frameworks plug in without modifying core orchestration. |
| S7 | **Capacity and placement** are verified before workload start. Record the host allocation and actual node placement, flag changes during the Run and never automatically scale the cluster during a trial. |
