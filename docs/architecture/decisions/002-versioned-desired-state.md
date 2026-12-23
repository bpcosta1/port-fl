# 002 - Versioned desired state and reconciliation

**Status** Accepted

## Context

Deployment and teardown span multiple resource managers. Requests can fail partway, and managed resources can change outside the platform. Experiments require a durable description of the actual conditions under which they run.

## Decision

Store immutable snapshots of Testbed Definitions and versioned desired Deployment configurations. Keep desired configuration, observed infrastructure state and deployment status separate. Reconcile deployment-owned resources through the selected [infrastructure, runtime and network providers](003-infrastructure-provider-boundary.md) using stable identity and idempotent operations.

Pin resolved infrastructure and experiment settings to each Run. Record changes and drift that affect an active run and apply change controls before disruptive reconciliation.

## Consequences

Retries operate on the same deployment identity. Teardown can resume after partial cleanup and preserve configuration and results. The system needs an ownership inventory and must coordinate overlapping lifecycle operations. See [provisioning](../provisioning.md).
