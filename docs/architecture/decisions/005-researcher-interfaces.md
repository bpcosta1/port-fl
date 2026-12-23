# 005 - Researcher interfaces and public API

**Status** Accepted

!!! note "Implementation status: Planned"
    The CLI, Python SDK, agent skill, public research API and research views in the web client are planned. See [Current capabilities](../../getting-started/current-capabilities.md) for what works today.

## Context

Researchers need to repeat studies from version-controlled files, inspect a resolved network before committing resources and compare evidence across Runs. A research group may also want to submit Experiments from a notebook or integrate PORT-FL into its own software on a private installation.

## Decision

Prioritize the command-line interface (CLI) for the researcher workflow. Provide a documented REST API for programmers. The CLI uses the Python SDK. The SDK and web client call the same API. The backend owns authorization, validation, Variant resolution, provisioning and Run lifecycle rules.

| Interface | Responsibility |
| --- | --- |
| CLI | Accept JSON or YAML files, preview a plan without provisioning, compare Variants, launch and monitor Runs, and retrieve evidence. Support noninteractive use, structured JSON output and predictable exit codes. |
| Python SDK | Share file loading, authenticated API calls, structured results and errors across the CLI, scripts and notebooks. |
| Agent skill | Teach coding agents how to prepare files, validate them, inspect a plan and interpret results using the CLI. Agents use the caller's permissions. A separate MCP server is out of scope. |
| Public REST API | Let authorized programs perform the research workflow directly, including managing inputs, inspecting Deployments, starting and stopping Runs and retrieving results. Document schemas, errors and version changes in the [API reference](../../reference/api.md). |
| Web client | Visualize resolved topologies and Variant differences, monitor Runs, compare results, browse artifacts and administer accounts. A full visual Experiment builder is outside the initial scope. |

**Public** describes a supported programming interface. Each installation stays on a private management network or a local machine. Operators control access. Research operations require authentication and resource permissions. Provider credentials, worker coordination and infrastructure control remain internal.

## Python SDK

The Python software development kit (SDK) provides one client for the CLI and for Python users. A researcher can load the same [JSON or YAML Experiment](../../reference/experiment-configuration/index.md#json-and-yaml) in a notebook or from the terminal. The SDK converts both formats to the same JSON request. The backend applies one set of validation and resolution rules.

For example, when a researcher asks for the status of a Run, the CLI reads the Run ID and output options. The client sends an authenticated request and returns structured data or a typed error. The CLI formats a table or JSON and sets the process exit code. A notebook can call the same client and use the returned data directly.

## Consequences

- Keep validation and planning separate from launch so a researcher or agent can review a resolved Experiment without allocating machines.
- A change to a research operation can affect multiple clients. Document compatibility and deprecations, and test clients against the same API contract.
- The CLI remains usable without the skill. Track compatibility of the Python interface separately from the REST API and CLI. Package distribution and release timing remain open.
