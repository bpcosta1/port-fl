# PORT-FL

**Provisioning and Orchestration of Reproducible Testbeds for Federated Learning** is a PESTI project at GECAD.

Does hierarchical aggregation help when a site uplink is slow? PORT-FL is designed to let researchers compare two ways of exchanging model updates on the same emulated devices, repeat the comparison under a constrained uplink, and inspect both observed network conditions and learning outcomes.

**Documentation site:** <https://bpcosta1.github.io/port-fl/>

## Current repository status

This repository is built on a FastAPI + PostgreSQL + React/TypeScript stack with modular capability packages scaffolded under `backend/app/` (`users`, `experiments`, `testbeds`, `deployments`, `runs`). The baseline authentication, database migration, OpenAPI TypeScript SDK generation, and test pipelines are in place; PORT-FL domain features are under active development.

## Quick start

```bash
cp .env.example .env
docker compose up -d db mailpit
```

Backend (`backend/`):

```bash
cd backend
uv sync
uv run bash scripts/prestart.sh
uv run fastapi dev
```

Frontend (project root):

```bash
bun install
bun run dev
```

Documentation site (project root):

```bash
uv run --group docs mkdocs serve -a 127.0.0.1:8001
```

## Documentation

- **For FL researchers**
  - [Core concepts](docs/guide/concepts.md)
  - [Designing an experiment](docs/guide/designing-an-experiment.md)
  - [Example research studies](docs/guide/example-studies.md)
  - [Interpreting results](docs/guide/interpreting-results.md)
- **For developers**
  - [Local setup](docs/development/local-setup.md)
  - [Testing and quality checks](docs/development/testing.md)
  - [Backend guide](backend/README.md) · [Frontend guide](frontend/README.md)
  - [Contributing guide](CONTRIBUTING.md)
- **Architecture & design**
  - [Requirements](docs/architecture/requirements.md)
  - [Domain model](docs/architecture/domain-model.md)
  - [Architecture overview](docs/architecture/overview.md)
  - [Code organization](docs/architecture/code-organization.md)
  - [Architecture decision records](docs/architecture/decisions/README.md)
