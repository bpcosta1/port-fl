# Glossary

Shared vocabulary across researcher guides, developer guides and architecture documents. For formal entity relationships and lifecycles, see the [Conceptual domain model](../architecture/domain-model.md).

## Core domain concepts

**Experiment**
:   A structured study defining a research question, execution bounds (`stop_on`, `max_duration`), cleanup policy, baseline specification and one or more named **Variants**.

**Variant**
:   One runnable configuration within an Experiment. The baseline Variant (`{}`) runs the authored baseline unchanged; alternative Variants apply [RFC 7396](https://datatracker.ietf.org/doc/html/rfc7396) overrides to vary one or more factors.

**Testbed Definition**
:   A reusable, versioned declarative description of experimental nodes (compute runtime and CPU/memory/storage budgets), subnets, links, scheduled link conditions and firewall rules. Can be authored explicitly or generated automatically for FL-only studies.

**Deployment**
:   One live provisioned instance of a saved Testbed Definition running on a compatible execution environment. Tracks desired configuration, observed infrastructure state, drift and status.

**Run**
:   One researcher-triggered, bounded execution attempt of a single Variant on a compatible Deployment. Pins effective configuration, seeds, software digests, dataset/partition hashes, observed network conditions and collected evidence under an immutable Run ID.

## Roles and access

**Researcher**
:   A platform user (`is_superuser = false`) who signs in to design and compare studies and manage their own account settings.

**Operator**
:   An installation administrator (`is_superuser = true`) who manages accounts, password resets, quotas, installation modes and infrastructure provider credentials.

## Workloads and integrations

**NVFLARE Job**
:   A packaged [NVIDIA FLARE](https://nvflare.readthedocs.io/) federated learning application (`meta.json`, application code and optional PORT-FL `portfl.json` manifest) referenced via `artifact://jobs/...`.

**GHOSTS**
:   The [CMU SEI GHOSTS](https://cmu-sei.github.io/GHOSTS/) framework used on workstation VMs (`workload.ghosts`) to generate realistic benign user activity such as web browsing and email.

**Custom Python task**
:   A researcher-supplied Python 3 script declared under `workload.custom.tasks` and executed on a named node with `/run/portfl/context.json` and `node://` IP resolution.

**`portfl.json`**
:   Optional companion manifest packaged inside an NVFLARE Job declaring compatible FL patterns, NVFLARE version, recommended software environment and configurable numeric hyperparameters.

## Networking and infrastructure

**Experimental network**
:   The isolated data-plane network carrying model updates, GHOSTS traffic and custom task traffic under PORT-FL's declared links, impairments and firewall rules. Kept strictly separate from **management traffic**.

**Management traffic**
:   Control-plane communication used by PORT-FL for provisioning, Job administration, health checks and artifact collection. Disabling an experimental link (`enabled: false`) never drops management connectivity.

**Standalone mode**
:   Installation mode running container-only Deployments on a single operator-supplied Linux host with K3s.

**DIATEAM mode**
:   Installation mode integrating with GECAD's DIATEAM cyber range via **HAPI** to provision either reusable K3s worker VMs (for container Deployments) or dedicated VMs per experimental node (for VM Deployments).

**Clabernetes**
:   Preferred candidate Kubernetes network provider for realizing container topologies and point-to-point experimental links on K3s, pending [prototype validation](../architecture/experimental-network.md#prototype-acceptance-checks).

## Evidence and reproducibility

**Basic Run record**
:   Metadata automatically recorded for every Run regardless of `outputs`: IDs, timestamps, stop reason, resolved settings, seeds, digests, partition hashes, link schedule timestamps, drift and file checksums.

**Collection status**
:   Per-output completeness marker in a Run inventory: `complete`, `partial`, `unavailable`, `unsupported` or `failed`.

**Cleanup policy (`execution.cleanup_between_runs`)**
:   Controls Deployment lifecycle after a Run: `"teardown"` (default - release resources), `"reset_workloads"` (reuse verified infrastructure after resetting workload state and initial link conditions) or `"keep"` (leave running for inspection).
