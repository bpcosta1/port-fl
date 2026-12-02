# Conceptual domain model

| Concept | Responsibility |
| --- | --- |
| Experiment | Names the research question, describes the comparison and identifies outcomes and settings to vary. Contains one baseline Variant and any alternatives. |
| Variant | One runnable setup within an Experiment. Alternatives specify differences from the baseline. The resolved setup selects an application version, training and data settings, participant roles and communication, placement, a saved Testbed Definition and network conditions. |
| Testbed Definition | Reusable specification of compute nodes, interfaces, switches, links and resource settings. Researchers can design it directly or accept a proposed topology. Multiple Variants can use the same definition. |
| Deployment | One provisioned instance of a saved Testbed Definition in an execution environment. Tracks its resolved desired configuration, observed resources and status. Provisioning can proceed independently of an Experiment. |
| Run | One attempt to execute one Variant on one compatible Deployment. Captures the resolved inputs at start, then records observations, events, drift, metrics and results under its own identity. |

![Conceptual domain model](diagrams/generated/domain-model.svg)

## What changes across trials

For an uplink study, the baseline and constrained Variants can select the same FL application, participants and dataset partitions. The constrained Variant changes one directional network setting. Before launch, resolve both setups and flag differences outside the declared comparison. Verify that the deployment realizes the selected settings and placement.

Saving edits to a Testbed Definition preserves earlier saved content. A Deployment pins the content used to provision it. Retrying reconciles that same Deployment. Provisioning again creates an independent instance with its own allocations.

Repeating a Variant creates a new Run. Each Run retains its effective FL and infrastructure settings, including the seed and observed conditions, so later edits to the baseline or testbed leave past trials interpretable. Compatible Runs can reuse a Deployment after workload reset and network verification. Teardown releases deployment-owned resources and preserves the definitions and Run records.
