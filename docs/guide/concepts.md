# Core concepts

PORT-FL separates **what you want to compare** from **where it runs** so experiments stay reproducible even when you edit a topology or repeat trials later.

| Concept | What it means for your study |
| --- | --- |
| **Experiment** | Your research question, target outcomes, and the factors you plan to vary. Contains one baseline **Variant** and any number of alternatives. |
| **Variant** | One concrete runnable setup inside an Experiment. Alternatives express only what differs from the baseline—such as an aggregation rule, participant topology, or a single link's upload cap—so unintended differences can be flagged before launch. |
| **Testbed Definition** | A reusable declarative specification of compute nodes, interfaces, virtual switches, links, and resource budgets. Saving edits preserves earlier saved versions so past trials remain traceable. |
| **Deployment** | A provisioned instance of a saved Testbed Definition running on a standalone K3s host or DIATEAM environment. Multiple compatible Runs can reuse a Deployment after workload reset and network verification. |
| **Run** | One execution attempt of a single Variant on a compatible Deployment. Each Run pins its effective FL and infrastructure inputs—including random seed and observed link conditions—so later edits never invalidate past results. |

## Next steps

- Follow a step-by-step study in [Designing an experiment](designing-an-experiment.md).
- Browse [Example research studies](example-studies.md) for controlled comparison templates.
- See the [Conceptual domain model](../architecture/domain-model.md) for lifecycle details and diagrams.
