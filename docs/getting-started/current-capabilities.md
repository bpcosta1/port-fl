# Current capabilities

This page tracks what is implemented in the current repository versus what is planned or proposed.

## Documentation status labels

Every guide and reference page carries a status banner so readers arriving from search results or direct links can tell whether a capability is usable today.

| Status | Meaning |
| --- | --- |
| **Available** | Implemented and usable in the current version. |
| **Experimental** | Implemented, with known limitations or incomplete coverage. |
| **Planned** | Intended functionality defined in the requirements and awaiting implementation. |
| **Proposal** | Design specification under consideration and subject to revision before implementation. |

Architecture decision records under [Architecture decisions](../architecture/decisions/README.md) keep their **Accepted** status to record chosen design direction. An accepted ADR does not mean its implementation is complete.

## Capability matrix

| Area | Status | Scope |
| --- | --- | --- |
| Web console and navigation shell | **Available** | React + TypeScript console served by Vite (dev) or FastAPI (built bundle). |
| Local email/password authentication | **Available** | JWT access tokens, active-account checks, `/api/v1/login/*` endpoints. |
| User self-service settings | **Available** | Update profile name/email, change password, delete own non-superuser account. |
| Operator user administration | **Available** | Admin panel to create, edit, deactivate, delete and reset passwords for accounts. |
| Optional open signup and email recovery | **Available** | Controlled via `ALLOW_OPEN_REGISTRATION` and SMTP configuration. |
| OpenAPI specification and TypeScript SDK | **Available** | FastAPI Swagger UI at `/docs` and generated client in `web/src/client/`. |
| Local hyperparameter merge exercise | **Available** | Runnable Python 3 snippet demonstrating parameter validation against a sample manifest. |
| Backend capability package scaffolding | **Available** | Package skeletons under `backend/app/` (`users`, `experiments`, `testbeds`, `deployments`, `runs`). |
| Experiment schema and Variant resolution | **Proposal** | Field definitions and resolution rules are under review. |
| [JSON and YAML Experiment files](../reference/experiment-configuration/index.md#json-and-yaml) | **Planned** | Choose either format in the CLI or Python SDK. Both use the same schema. |
| CLI | **Planned** | Primary workflow for JSON/YAML files, validation, previews, Run control and evidence retrieval. |
| Agent skill | **Planned** | Guides coding agents through the same CLI workflow. |
| [Public research API](../reference/api.md#planned-public-research-api) | **Planned** | Documented REST operations for authorized programs on a private installation. |
| Web client for research | **Planned** | Topology previews, Variant comparisons, live Run monitoring, results and artifacts. |
| [Python SDK](../architecture/decisions/005-researcher-interfaces.md#python-sdk) | **Planned** | Shared research API client for the CLI, scripts and notebooks. |
| Infrastructure provisioning (Standalone K3s / DIATEAM HAPI) | **Planned** | Provider contracts accepted in [ADR-003](../architecture/decisions/003-infrastructure-provider-boundary.md); adapters not yet implemented. |
| Experimental networking (links, impairments, schedules, policies) | **Proposal** | Clabernetes candidate pending [prototype validation](../architecture/experimental-network.md#prototype-acceptance-checks). |
| Workload adapters (NVFLARE, GHOSTS, custom Python scripts) | **Proposal** | Uniform node contract accepted in [ADR-004](../architecture/decisions/004-framework-independent-execution.md); adapters not yet implemented. |
| Run evidence, captures and artifact libraries | **Planned** | Evidence inventory and collection status semantics specified; collectors not yet implemented. |

## Next steps

- Ready to sign in or manage accounts? Continue to [Accessing the platform](accessing-the-platform.md).
- Want to design a candidate study using the proposed format? Go to [Your first experiment](first-experiment.md).
- Want to help build the planned capabilities? Go to [Developer getting started](../development/getting-started.md).
