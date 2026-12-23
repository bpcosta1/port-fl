# 004 - Pluggable workload execution and NVFLARE Jobs

**Status** Accepted

## Context

Researchers need to compare centralized and hierarchical FL workflows and run bounded non-FL studies, including GHOSTS traffic capture for subsequent training. The same infrastructure and evidence handling should serve both kinds of study. NVFLARE supplies the FL runtime and the researcher supplies the training application.

## Decision

Keep workload definitions separate from infrastructure topology and structure execution in **two layers**.

1. **Layer 1 - Uniform Node Execution and Evidence Contract:**
    - Nodes use container images or VM templates. FL-only studies can generate these nodes from participant counts and shared defaults. All studies use the same resolved Testbed Definition boundary.
    - PORT-FL injects a uniform read-only context (`/run/portfl/context.json` via ConfigMap/volume for containers or cloud-init/guest bootstrap for VMs) carrying `run_id`, `node_id`, `role`, `seed`, resolved experimental-interface endpoints, `/data/input`, `/run/portfl/output` and workload parameters.
    - Workloads can emit structured timestamped lifecycle and metric events (`/run/portfl/output/events.jsonl`, such as `round_start`, `round_end`, `client_update` and `eval_metric`) and output artifacts (`/run/portfl/output/artifacts/`). PORT-FL aligns platform-collected system and experimental interface telemetry against these event timestamps per Run (informed by round-aligned FL observability toolkits such as FedMon, without coupling to a Docker-only external stack).
2. **Layer 2 - Pluggable Workload Adapters, Logical Topology Compilation and Observers:**
    - `workload.fl` accepts packaged NVFLARE Jobs for centralized training or one level of hierarchical aggregation. The adapter resolves participants, checks Job compatibility, provisions startup kits and submits the Job. The application owns the training and aggregation algorithms.
    - PORT-FL can partition a source dataset or bind existing inputs to trainers, including artifacts from prior Runs. Record the resulting hashes per trainer.
    - `workload.ghosts` and `workload.custom` are separate modules. Mixed workloads use explicit nodes. Capture and flow requests belong to `outputs`.

## Consequences

- Infrastructure provisioning and Run lifecycle management remain independent of the FL framework.
- Switching patterns requires a Job that supports both workflows or a compatible replacement. A transport relay alone cannot perform hierarchical aggregation.
- Decentralized workflows and other FL adapters are deferred. Validate experimental-interface binding, startup-kit generation and hierarchical Job behavior before implementation. See [Experiment resolution](../experiment-resolution.md).

References: [NVIDIA FLARE documentation and examples](https://nvidia.github.io/NVFlare/catalog/), [Flame: Simplifying Topology Extension in Federated Learning (SoCC '23)](https://doi.org/10.1145/3620678.3624665).
