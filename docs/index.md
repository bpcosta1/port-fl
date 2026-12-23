# PORT-FL

**Provisioning and Orchestration of Reproducible Testbeds for Federated Learning** is a research platform developed at GECAD. It is designed to let researchers vary one experimental condition - such as a training parameter, aggregation hierarchy or network uplink limit - and measure how that change affects both model learning and network traffic.

!!! info "Implementation status"
    Every page in this site states whether its subject is **Available**, **Experimental**, **Planned** or a **Proposal**.

    - **Available today:** The web console, FastAPI backend, PostgreSQL migrations, local account authentication, user settings, operator account administration and the [local hyperparameter resolution exercise](reference/integrations/hyperparameters.md#try-it-locally).
    - **Planned / Proposal:** Experiment submission, testbed provisioning, network impairment control, NVFLARE execution, GHOSTS execution and evidence collection. See [Current capabilities](getting-started/current-capabilities.md) for the full matrix.

## Use PORT-FL (Researchers and Operators)

New to the platform or joining a research unit such as GECAD?

| Goal | Start here |
| --- | --- |
| Understand the platform and its scope | [What is PORT-FL?](getting-started/what-is-port-fl.md) · [Current capabilities](getting-started/current-capabilities.md) |
| Sign in, manage your account or administer users | [Accessing the platform](getting-started/accessing-the-platform.md) |
| Walk through a minimal experiment file | [Your first experiment](getting-started/first-experiment.md) |
| Learn the research model and study design rules | [Core concepts](guide/concepts.md) · [Reproducibility](guide/reproducibility.md) |
| Browse standardized study templates | [Example studies](guide/examples/index.md) |
| Look up configuration fields or integrations | [Experiment configuration reference](reference/experiment-configuration/index.md) · [Glossary](reference/glossary.md) |

## Develop PORT-FL (Contributors)

Building backend capabilities, console views, integrations or documentation?

| Goal | Start here |
| --- | --- |
| Orient yourself in the repository | [Developer getting started](development/getting-started.md) |
| Run the stack locally | [Local development](development/local-setup.md) |
| Understand module boundaries and naming | [Code organization](architecture/code-organization.md) |
| Work on FastAPI or the React console | [Backend development](development/backend.md) · [Frontend development](development/frontend.md) |
| Run tests, linters and CI checks | [Testing and quality](development/testing.md) · [Contributing](development/contributing.md) |
| Review system design and decisions | [Architecture overview](architecture/overview.md) · [Requirements](architecture/requirements.md) |
