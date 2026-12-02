# 004 - Framework-independent FL execution

**Status** Accepted

## Context

Researchers need to compare centralized and decentralized FL workflows and use both predefined and custom learning applications. The same infrastructure can serve applications with different roles and communication requirements.

## Decision

Keep FL configuration separate from infrastructure topology. Assign participant roles and communication relationships in the Variant’s FL setup and bind them to generic provisioned nodes at execution time. Define an application integration boundary for execution requirements, lifecycle and evidence collection. Applications own learning models and algorithms.

## Consequences

Infrastructure provisioning operates independently of any FL framework. The execution subsystem validates application requirements and retrieves application-specific status and results through the integration boundary.

Flower and NVIDIA FLARE are candidates. NVIDIA FLARE is particularly relevant because its examples cover both centrally coordinated and decentralized peer-to-peer workflows. Framework selection and application packaging remain open. [Flower Deployment Runtime](https://flower.ai/docs/framework/how-to-run-flower-with-deployment-engine.html), [Flower network communication](https://flower.ai/docs/framework/ref-flower-network-communication.html), [NVIDIA FLARE tutorials and examples](https://nvidia.github.io/NVFlare/catalog/).
