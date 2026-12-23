# What is PORT-FL?

!!! info "Status: Overview (Available foundation, Planned experiment platform)"
    The web console, API and account management are **Available** today. Experiment provisioning, workload execution and telemetry collection are **Planned**. See [Current capabilities](current-capabilities.md) for details.

**PORT-FL** (**Provisioning and Orchestration of Reproducible Testbeds for Federated Learning**) is a research platform built for teams conducting controlled, repeatable distributed machine learning studies, starting with researchers and supervisors at GECAD.

## Why PORT-FL exists

Evaluating a federated learning (FL) method under realistic network conditions requires coordinating several fragile moving parts at once:

- Spinning up multiple participants (containers or full operating system VMs) with known resource limits.
- Enforcing repeatable network topologies, directional link limits, packet loss, scheduled outages and firewall isolation rules.
- Running distributed workloads - FL training, synthetic user traffic generation or custom sensors - without conflating management traffic with experimental traffic.
- Pinning exact software versions, dataset splits, random seeds and observed network conditions so another researcher can inspect and repeat the comparison.

PORT-FL separates the **scientific comparison** from the **underlying infrastructure**. Researchers author [JSON or YAML Experiment files](../reference/experiment-configuration/index.md#json-and-yaml) that express a baseline and named Variants. Each Variant overrides only the factor under investigation, so unintended differences can be flagged before launch.

## How researchers will use PORT-FL

The planned command-line interface (CLI) is the primary way to validate an Experiment file, preview its Variants, start Runs and collect results. An agent skill will guide coding agents through those same steps. Use the planned web views to inspect the network, follow training and compare outcomes side by side.

Programmers will be able to call the authenticated REST API directly on a private installation. The planned [Python SDK](../architecture/decisions/005-researcher-interfaces.md#python-sdk) will let scripts and notebooks load the same files and use the same API client as the CLI.

## Who this documentation serves

| Audience | What you will find here | Recommended path |
| --- | --- | --- |
| **Researchers** | Account access, conceptual model, study design guides, reproducibility guidance, standardized example studies and configuration reference | [Accessing the platform](accessing-the-platform.md) -> [Your first experiment](first-experiment.md) -> [Researcher guide](../guide/concepts.md) |
| **Operators** | Account provisioning, password resets and role permissions today; future installation and range administration guides | [Accessing the platform](accessing-the-platform.md#operator-administration) -> [Provisioning and lifecycle](../architecture/provisioning.md) |
| **Developers** | Local setup, vertical backend architecture, frontend console conventions, testing, API reference and architecture decisions | [Developer getting started](../development/getting-started.md) -> [Local development](../development/local-setup.md) -> [Code organization](../architecture/code-organization.md) |

## Next steps

- Check what is ready to run in [Current capabilities](current-capabilities.md).
- Sign in to an installation using [Accessing the platform](accessing-the-platform.md).
- Inspect a complete experiment specification in [Your first experiment](first-experiment.md).
