# Requirements

This page defines the observable capabilities PORT-FL aims to deliver. Use it to decide whether a proposed change belongs in scope and what a researcher or operator should be able to verify. The [researcher guide](../guide/designing-an-experiment.md) explains the workflow, and the [architecture overview](overview.md) explains how the system supports it.

## Local authentication and access

- Users sign in with a local email address and password. The API issues a JWT access token and checks the account is active before granting authenticated access.
- Researchers (`is_superuser=false`) use the research console and manage their own account settings. Account administration requires an operator (`is_superuser=true`).
- Operators create and manage researcher accounts and can set a new password from **Admin → Users → Edit User**. Shared installations default to operator-provisioned accounts. Set `ALLOW_OPEN_REGISTRATION=true` to allow visitors to self-register as researchers.
- SMTP is optional. When SMTP is configured, researchers can request a password recovery link. Otherwise, the console directs them to their operator for a password reset.

## Researcher workflow

1. **Define the Experiment.** Name the research question, select outcomes, and specify a baseline and the factors to vary.
2. **Configure the learning application.** Select an application version, participant roles and communication topology. Set the training budget, dataset partitions and other controls supported by the application.
3. **Design the comparison.** Define alternative Variants and review their resolved differences from the baseline. Flag differences outside the intended factors.
4. **Review the testbed.** Inspect the proposed participant placement and network paths. Edit a reusable Testbed Definition visually when needed. Configure compute images, CPU, memory, storage, interfaces and switches. Select a link to set directional delay, jitter, rate or loss, or configure background traffic endpoints, load and timing.
5. **Provision and run.** Provision a saved testbed, inspect allocations and readiness, and launch repeated Runs of each Variant on a compatible Deployment. Support predefined and custom applications, including centralized and decentralized workflows where the application supports them.
6. **Compare and reproduce.** Review status, events, logs, metrics and results against the chosen outcomes. Inspect the effective settings for each Run and recreate its infrastructure from the pinned definition. Researchers can retry failed provisioning, reuse compatible Deployments and tear them down independently of their Run records.

## System constraints

| ID | Observable requirement |
| --- | --- |
| S1 | Support a standalone Linux host with single-node K3s, Open vSwitch and containerized services packaged with Helm. |
| S2 | In DIATEAM mode, acquire, verify, reuse and retire a K3s server VM through the HAPI integration. Support adding K3s workers before a Run for declared capacity or placement. Kubernetes schedules the FL participant Pods in both modes. |
| S3 | Preserve desired configuration, observations and status separately. Retry idempotently and clean up owned resources while retaining shared infrastructure and records. |
| S4 | Enforce the declared experimental paths for workload and synthetic traffic while preserving separate Kubernetes management connectivity. |
| S5 | Pin effective inputs, versioned artifacts and evidence to each Run. Surface changes and drift that affect an active trial. |
| S6 | Provision infrastructure independently of the FL application. Isolate provider-specific operations and keep learning algorithms within applications. |
