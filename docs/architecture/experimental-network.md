# Experimental networking

!!! warning "Status: Proposal"
    The experimental networking architecture and Clabernetes candidate integration are **Proposals** pending prototype validation on K3s and HAPI verification with GECAD.

Both container environments use the same network design. In Standalone the experimental nodes share one Linux host. In DIATEAM, HAPI supplies the K3s host VMs and the connectivity between them, while the container network provider builds the experimental topology across those hosts. For dedicated VM nodes, PORT-FL requests the experimental network directly through HAPI.

The [Testbed configuration reference](../reference/experiment-configuration/testbed.md) defines subnets, nodes, named subnet-to-subnet links, directional conditions, dynamic schedules, automatic per-client FL links (`testbed.client_links`), communication policy and link-level telemetry (`outputs.links`). Traffic mirroring, cyclic topologies and explicit router, switch or interface declarations remain future design targets.

## A shared campus uplink

Suppose two trainers send updates through one campus gateway. The study limits the campus uplink to 10 Mbps. Both trainers must compete for that same 10 Mbps of capacity. Giving each trainer a separate 10 Mbps limit could allow 20 Mbps in total and change the research question.

![Two trainers reach the central server through one shared uplink between gateways](diagrams/generated/experimental-network.svg)

Measure bytes at the campus end of the uplink, in the same direction for each Variant. For a hierarchical comparison, place the intermediate aggregator on the trainers' side and confirm that trainer updates reach it locally. A [logical aggregation group](experiment-resolution.md#distributed-nvflare-execution) alone cannot establish which route the packets took.

## Container node ownership

[Clabernetes](https://c9s.run/docs/architecture) is the preferred candidate for both K3s environments. Its [Node and Link resources](https://c9s.run/docs/concepts/nodes-and-links) describe container nodes and point-to-point connections. A subnet with several members still needs a design for switching, addressing and routing. The prototype must demonstrate that mapping.

| Component | Responsibility in the proposed integration |
| --- | --- |
| PORT-FL controller | Resolve topology and placement, combine runtime and network requirements into a single plan and track Deployment ownership. |
| Kubernetes runtime provider | Supply image, command, resource and input requirements. Observe the resulting Pod, start the workload when ready and collect its outputs. |
| Clabernetes network provider | Submit the combined node definitions and links through the Kubernetes API. Observe network readiness and remove those definitions at teardown. |
| Clabernetes and Kubernetes controllers | Reconcile the node definitions into running Pods and connect the requested interfaces. |

The runtime provider must never create a second Pod for a node managed by Clabernetes. A retry reconciles the original definition. Teardown removes the owning resources so their controllers do not recreate deleted Pods.

## Inferred addressing, routing and isolation

- **Management traffic** includes provisioning, administration and artifact collection. Keep these paths available to authorized platform components.
- **Experimental traffic** includes model updates, GHOSTS activity and script-generated requests. Allocate stable private addresses per Deployment, configure routes and inject verified experimental endpoints into each node's context.
- **Isolation** requires checking both allowed and denied connections against the [communication policy](../reference/experiment-configuration/testbed.md#communication-policy). Test that workloads cannot bypass a constrained or denied path through a default Pod interface, management address or alternate route.

For each directional link, retain the requested conditions, units, observed settings and measurement point. For a proposed scheduled change, record the requested time relative to workload start and when the change actually took effect. Preserve missed changes in the Run evidence.

## Multi-host placement (K3s)

A healthy worker can schedule Pods even when the experimental path between workers is unusable. Before launch, check actual placement, permitted host-to-host traffic, usable packet size and bidirectional reachability across the selected transport. Confirm that the underlying path has enough capacity for the intended conditions. Record which links cross hosts so researchers can interpret differences between Runs.

## VM-per-node networking (DIATEAM and future VM providers)

For `runtime: "vm"`, the network provider attaches dedicated VMs to range networks. Verify available routing, policy enforcement, link controls and capture access with GECAD. A template that boots successfully establishes only compute readiness. Block a study that requires an unverified network feature. See the [capability matrix](provisioning.md#capability-matrix).

## Prototype acceptance checks

Run the same small NVFLARE study on one K3s host and across two workers. Set measurement tolerances before testing. Record versions, host resources, placement and observations for each trial.

| Check | Evidence needed |
| --- | --- |
| Node lifecycle | Each participant starts once with the expected image, inputs and context. Retrying provisioning creates no duplicate nodes. |
| Shared bottleneck | Concurrent uploads share the 10 Mbps uplink. Measure aggregate throughput and test the reverse direction independently. |
| Live conditions | Reduce the limit to 5 Mbps during training, then restore it. Record timing and verify that the same Pods and training Job continue. Check delay, jitter and loss separately. |
| Routing and isolation | Allowed peers connect over the experimental path. Denied peers and attempts to bypass the uplink fail. |
| Capture and evidence | Compare captured traffic with interface counters at the chosen boundary. Check for drops, duplicate observations and management traffic. |
| Cleanup | Remove the Deployment, verify its nodes and links disappear and confirm the reusable cluster can host the next trial. |

Use the results to decide whether to adopt Clabernetes. If a required capability is missing, document the gap and evaluate the [fallback described in ADR-001](decisions/001-platform-technology-baseline.md).
