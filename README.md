# PORT-FL

**Provisioning and Orchestration of Reproducible Testbeds for Federated Learning** is a PESTI project developed at GECAD.

Federated learning experiments are hard to reproduce when hardware placement, network impairments, and application parameters live in ad-hoc scripts. PORT-FL is designed to let researchers compare aggregation topologies on the same emulated devices under a constrained uplink and inspect both observed network conditions and learning outcomes.

**[Read the documentation](https://bpcosta1.github.io/port-fl/)**

## Current repository status

This repository is built on a FastAPI + PostgreSQL + React/TypeScript stack with modular capability packages scaffolded under `backend/app/` (`users`, `experiments`, `testbeds`, `deployments`, `runs`). The baseline authentication, database migration, OpenAPI TypeScript SDK generation, and test pipelines are in place; PORT-FL domain features are under active development.

Operators provision accounts and can reset researcher passwords from the Admin panel. Open signup is opt-in through `ALLOW_OPEN_REGISTRATION=true`. SMTP is optional for local accounts.

## Planned capabilities

- **Controlled experiment design.** Define an Experiment with a research question, a baseline Variant, and alternative Variants. Review unintended differences before execution.
- **Visual testbed and network review.** Inspect reusable, versioned Testbed Definitions, including compute resources, network links, directional impairments, and background traffic.
- **Reproducible provisioning.** Reconcile testbeds into K3s Deployments with isolated experimental networking on a standalone Linux host or a DIATEAM range.
- **Framework-independent execution.** Repeat Runs with pinned inputs and retain artifacts, observed network conditions, and workload results.

The [planned researcher workflow](docs/architecture/decisions/005-researcher-interfaces.md) prioritizes a CLI and agent skill. The CLI and Python SDK will accept [JSON or YAML Experiment files](docs/reference/experiment-configuration/index.md#json-and-yaml). The plan also includes a documented REST API for authorized programmers on private installations and web views for topology, monitoring and results.

## Quick start

```bash
cp -n .env.example .env
docker compose up -d db mailpit
```

Backend (`backend/`):

```bash
cd backend
uv sync
uv run bash scripts/prestart.sh
uv run fastapi dev
```

Web console (project root):

```bash
bun install
bun run dev
```

Documentation site (project root):

```bash
uv run --group docs mkdocs serve -a 127.0.0.1:8001
```

## Documentation

- **Getting started & researchers**
  - [What is PORT-FL?](docs/getting-started/what-is-port-fl.md) · [Current capabilities](docs/getting-started/current-capabilities.md)
  - [Accessing the platform](docs/getting-started/accessing-the-platform.md) · [Your first experiment](docs/getting-started/first-experiment.md)
  - [Core concepts](docs/guide/concepts.md) · [Reproducibility](docs/guide/reproducibility.md) · [Interpreting results](docs/guide/interpreting-results.md)
  - [Example studies](docs/guide/examples/index.md) ([Capture benign traffic](docs/guide/examples/capture-traffic.md), [Federated intrusion detection](docs/guide/examples/train-nids.md))
  - [Experiment configuration reference](docs/reference/experiment-configuration/index.md) · [Integrations](docs/reference/integrations/nvflare.md) · [Hyperparameters](docs/reference/integrations/hyperparameters.md)
- **For developers**
  - [Developer getting started](docs/development/getting-started.md) · [Local development](docs/development/local-setup.md)
  - [Backend development](docs/development/backend.md) · [Frontend development](docs/development/frontend.md)
  - [Testing and quality](docs/development/testing.md) · [API reference](docs/reference/api.md)
  - [Backend README](backend/README.md) · [Web README](web/README.md) · [Contributing guide](CONTRIBUTING.md)
- **Architecture & design**
  - [System overview](docs/architecture/overview.md) · [Requirements](docs/architecture/requirements.md)
  - [Domain model](docs/architecture/domain-model.md) · [Experiment resolution](docs/architecture/experiment-resolution.md)
  - [Code organization](docs/architecture/code-organization.md) · [Architecture decision records](docs/architecture/decisions/README.md)

## Contributing

See the [contributing guide](CONTRIBUTING.md) for branching and review, and [local setup](docs/development/local-setup.md) to run the stack.
