# Example research studies

These candidate studies illustrate the target researcher workflow. Each row describes an independent Experiment. Application capabilities determine the available variants and metrics.

| Research question | Vary | Hold fixed | Compare |
| --- | --- | --- | --- |
| Does one slow uplink delay training or change who contributes? | Reference network vs a 2 Mbit/s upload cap for client 4 | Dataset assignment, deadline, initial checkpoint, client selection and compute | Quality by round and elapsed time, missed deadlines and per-client contributions |
| Does hierarchy save cross-site traffic? | Direct client uploads vs one intermediate aggregator per site | Client devices, total compute budget including aggregators, site links, data placement and local training work | Bytes crossing site links, time to target quality and final quality on the same evaluation set |
| How well does peer learning tolerate a degraded link? | Reference vs impaired link on a fixed peer graph, optionally repeat on a second graph | Participant placement, local work, aggregation rule and partitions | Time to target and divergence between participant models |
| Which aggregation rule handles heterogeneous client data better? | Two rules supported by the same application | Logical topology, exact per-client partitions, initialization and sampling policy | Overall and worst-client validation quality across paired seeds |
| Does congestion affect clients differently from individual rate limits? | Separate capped uplinks vs a shared bottleneck under concurrent uploads | Clients, offered workload, training settings and total nominal capacity | Per-client completion times, queueing delay and timeout rate |

## Worked comparison

For the hierarchy study, name the baseline *Direct uploads* and the alternative *Site aggregation*. Place both on the same emulated devices and record which devices perform the extra aggregation. Keep the held-out evaluation data and each participant's training examples identical. Select a comparable local training budget when protocols assign different amounts of work to one round.

To ask whether hierarchy helps more on slow site links, run both topologies under both reference and constrained site-link profiles. Compare topologies within each profile. A direct upload on the reference network compared only with site aggregation on a constrained network would change two factors at once.

For repeated trials, pair seeds where the application supports them, reset model state between runs, and interleave variant order on a shared host. Verify the affected traffic path and effective settings. Retain failures, drift and timeouts alongside successful results. Report spread across trials and state when a target quality was never reached. These records let the researcher judge comparability and uncertainty.

See the [domain model](../architecture/domain-model.md) for identity and lifecycle and the [researcher workflow](designing-an-experiment.md) for authoring and execution.
