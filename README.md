# PORT-FL

**Provisioning and Orchestration of Reproducible Testbeds for Federated Learning** is a PESTI project developed at GECAD.

Federated learning experiments are hard to reproduce when hardware placement, network impairments, and application parameters live in ad-hoc scripts. PORT-FL lets researchers design controlled comparisons — for example, comparing aggregation topologies across the same emulated devices under a constrained uplink — while capturing both observed network conditions and learning outcomes.

**[Read the Documentation →](https://bpcosta1.github.io/port-fl/)**

## What PORT-FL does

- **Controlled experiment design:** Define an **Experiment** with a research question, baseline **Variant**, and alternative Variants, flagging any unintended differences before execution.
- **Visual testbed & network authoring:** Build reusable, versioned **Testbed Definitions** specifying compute resources, switches, links, directional network conditions (delay, jitter, rate, loss), and background traffic.
- **Reproducible provisioning:** Reconcile desired testbeds into K3s **Deployments** with isolated experimental networking (Open vSwitch + NetEm) on either a standalone Linux host or a DIATEAM range via HAPI.
- **Framework-independent FL runs:** Execute repeated **Runs** against compatible Deployments with pinned inputs, versioned artifacts, observed network state, and results so past trials remain comparable and reproducible.

## Documentation

The [official documentation site](https://bpcosta1.github.io/port-fl/) is the primary reference for researchers and developers:

- **Researcher guide:** [Core concepts](docs/guide/concepts.md) · [Designing an experiment](docs/guide/designing-an-experiment.md) · [Example studies](docs/guide/example-studies.md) · [Interpreting results](docs/guide/interpreting-results.md)
- **Architecture:** [Requirements](docs/architecture/requirements.md) · [Domain model](docs/architecture/domain-model.md) · [Architecture overview](docs/architecture/overview.md) · [Code organization](docs/architecture/code-organization.md) · [ADRs](docs/architecture/decisions/README.md)
- **Development:** [Local setup](docs/development/local-setup.md) · [Testing and quality checks](docs/development/testing.md)

## Status

PORT-FL is under active development. The FastAPI + PostgreSQL + React/TypeScript platform baseline — including authentication, database migrations, OpenAPI TypeScript SDK generation, CI/CD, and documentation publishing — is in place with capability packages scaffolded under `backend/app/` (`users`, `experiments`, `testbeds`, `deployments`, `runs`). Domain workflows, infrastructure reconciliation, and FL execution orchestration are being built incrementally against the architecture specs.

Operators provision accounts and can reset researcher passwords from the Admin panel. Open signup is opt-in through `ALLOW_OPEN_REGISTRATION=true`. SMTP is optional for local accounts.

## Contributing

Contributions, design reviews, and bug reports are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for the branching, PR, and review workflow, and [Local setup](docs/development/local-setup.md) to run the stack locally.
