# Conceptual domain model

!!! note "Status: Planned"
    This page defines the planned core domain entities and their intended lifecycles. Backend packages (`experiments`, `testbeds`, `deployments`, `runs`) are currently scaffolded. See [Current capabilities](../getting-started/current-capabilities.md).

| Concept | Responsibility |
| --- | --- |
| **Experiment** | Names the research question, target outcomes, run bounds (`max_duration`, stop condition), cleanup policy (`teardown` by default), and baseline specification (`workload`, optional `testbed` and `outputs`). Contains one baseline Variant and zero or more alternative Variants (supporting both comparative studies and single-variant bounded runs such as dataset generation). |
| **Variant** | One runnable setup within an Experiment. Alternatives express only overrides over the baseline - such as a link impairment, aggregation rule, logical communication pattern, dataset split or node script. Resolution merges overrides onto the baseline so unintended differences can be flagged before launch. |
| **Testbed Definition** | Reusable declarative specification of compute nodes (`runtime: container \| vm` and resource budgets), interfaces, switches, directional link profiles, optional traffic mirroring and high-level connectivity/isolation rules. Saving edits preserves earlier versions. Multiple Variants and Experiments can reference the same definition. |
| **Deployment** | One provisioned instance of a saved Testbed Definition in a compatible execution environment (verified against environment runtime and networking capabilities). Tracks desired configuration, observed resources, drift and status. Managed primarily by run lifecycles, with explicit teardown or reuse policies. |
| **Run** | One researcher-triggered execution of one Variant on one compatible Deployment. Pins the resolved configuration, dataset or partition hashes, and any random seed used. Monitors execution until workload completion or `max_duration` and records events, telemetry, drift and output artifacts under its own identity. |

![Conceptual domain model](diagrams/generated/domain-model.svg)

## Internal domain model vs. initial authoring format

The domain model above represents PORT-FL's full internal topology vocabulary, including node interfaces, virtual switches and traffic mirroring. In the initial [Experiment configuration](../reference/experiment-configuration/testbed.md#boundary-with-the-internal-domain-model), researchers author higher-level `subnets`, `nodes`, `links`, `client_links` and `policy` rules; PORT-FL's resolution layer derives the internal interfaces, virtual switches, gateways and routes automatically. Explicit interface, switch and port-mirroring declarations are deferred to later schema revisions without changing the underlying domain model.

## Planned lifecycle across trials

For an FL uplink study, the baseline and constrained Variants can select the same FL application, logical participants and dataset partitions while changing one directional link setting. For a hierarchical comparison, the alternative Variant can change `workload.fl.communication.pattern` from `centralized` to `hierarchical` on the same Testbed Definition. For a dataset-generation study, a single-variant Experiment can run GHOSTS and custom scripts on VM nodes for a fixed duration and publish the captured traffic as a versioned Dataset Artifact for later FL Experiments.

Before launch, PORT-FL resolves every Variant against the baseline, flags differences outside the declared comparison, and verifies that the target execution environment satisfies all requested node runtimes and networking capabilities.

Saving edits to a Testbed Definition preserves earlier saved content. A Deployment pins the content used to provision it. Retrying reconciles that same Deployment; provisioning again creates an independent instance with its own allocations.

Repeating a Variant creates a new Run. Each Run retains its effective workload, dataset and infrastructure settings, including seed and observed conditions, so later edits to the baseline or testbed leave past trials interpretable. Between Runs, `execution.cleanup_between_runs` (`teardown` by default, `reset_workloads` or `keep`) governs whether resources are recreated or reset before reuse so deployed state never silently drifts from desired configuration. Teardown releases deployment-owned resources while preserving definitions, artifacts and Run records.

See [Experiment resolution](experiment-resolution.md) for the backend resolution algorithms and [Experiment configuration](../reference/experiment-configuration/index.md) for authoring syntax.
