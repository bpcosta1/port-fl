# Designing an experiment

Suppose one participant uploads its model updates over a slow link. Does training take longer, or does that participant miss a deadline and contribute less often? In the planned workflow, start with that question and specify two outcomes: time to a target validation score and the number of accepted updates from each participant.

1. **Define the baseline.** Select an application version, coordinator and clients, starting checkpoint, per-client dataset partitions, training budget, selection policy and deadline. Check that the application can report contributions as well as validation scores.
2. **Review placement.** PORT-FL proposes compute nodes and network paths for the participants. Inspect which clients share an uplink and save the concrete testbed. Researchers designing a network directly can start in the topology editor.
3. **Add a Variant.** Cap client 4's upload to the coordinator at 2 Mbit/s. Review the direction and affected flows. If other clients share that segment, choose whether to isolate client 4 or study a shared bottleneck. Inspect the resolved differences against the baseline before starting.
4. **Plan repetitions.** Use the same initial checkpoint and exact partition assignment within each pair of trials. Pair seeds where supported, reset workload state between Runs, and interleave variant order on a shared host to reduce order effects.
5. **Verify and run.** Provision a compatible Deployment, confirm the experimental path and effective cap, and launch one Run per trial. Save observed conditions alongside application outcomes so a failed network setup can be distinguished from a training failure.

See [interpreting results](interpreting-results.md) for comparing the trials and the [domain model](../architecture/domain-model.md) for what persists when a testbed changes.
