# Example studies

!!! note "Status: Planned"
    All studies on this section illustrate the planned PORT-FL researcher workflow and configuration format. Complete JSON files live under `docs/examples/` and are embedded directly from source so downloads and rendered blocks always match.

Every study follows the same ten-part research template: **Research question**, **Hypothesis**, **Prerequisites**, **Experimental design**, **Configuration**, **Execution**, **Measurements**, **Analysis**, **Limitations** and **Reproducibility**.

For a minimal single-file walkthrough before diving into multi-variant studies, start with [Your first experiment](../../getting-started/first-experiment.md) in [JSON](../../examples/centralized/experiment.json) or [YAML](../../examples/centralized/experiment.yaml).

## Complete downloadable studies

| Study | What varies | What stays fixed | Primary measurements | Configuration |
| --- | --- | --- | --- | --- |
| [Client scaling](client-scaling.md) | 10, 50 and 100 trainers | Job, CIFAR-10 source, IID strategy, seed and per-node container budget | Round duration, CPU/RAM/network utilization, validation quality | [experiment.json](../../examples/client-scaling/experiment.json) |
| [Hierarchical aggregation](hierarchical-aggregation.md) | 3 balanced groups (4/4/4) vs. uneven groups (6/4/2) | 12 VM trainers, 3 aggregators, Dirichlet split and seed | Group completion times, round duration, system metrics | [experiment.json](../../examples/hierarchical-aggregation/experiment.json) |
| [Network impairments](network-impairments.md) | Baseline vs. isolated asymmetric upload cap vs. compound degraded uplink vs. scheduled congestion and outage | 4 trainers on campus/hospital subnets, Dirichlet split, Job and parameters | Per-link throughput/drops, round duration, outage recovery, convergence | [experiment.json](../../examples/network-conditions/experiment.json) |
| [Enterprise network](enterprise-network.md) | Centralized vs. hierarchical aggregation; isolated WAN outage vs. compound WAN degradation and outage | 11 VMs across 7 subnets, baseline links, per-trainer datasets, GHOSTS and custom log script | Link throughput/drops, subnet PCAPs, completion time, synthetic denial logs | [experiment.json](../../examples/enterprise-network/experiment.json) |
| [Capturing benign traffic](capture-traffic.md) | Single 30-minute capture Variant | 4 VMs (2 GHOSTS workstations, web/mail servers), policy and profiles | Server-subnet flows (Parquet), bounded PCAP, GHOSTS activity logs | [capture.json](../../examples/intrusion-detection/capture.json) |
| [Federated intrusion detection](train-nids.md) | Learning rate `0.001` vs. `0.0003` | Frozen benign training split, 4 container trainers, partition seed and evaluation protocol | False-positive rate on held-out benign flows, round events, final checkpoints | [training.json](../../examples/intrusion-detection/training.json) |

## Additional candidate study designs

Researchers adapting these templates can also construct controlled studies for questions such as:

| Research question | Vary | Hold fixed | Compare |
| --- | --- | --- | --- |
| Does one slow client delay rounds or change who contributes? | Reference network vs. a 2 Mbps upload cap on client 4 | Dataset assignments, round deadline, initial checkpoint, client selection and compute | Quality by round and elapsed time, missed deadlines and per-client participation |
| Which aggregation algorithm handles non-IID data better? | Two algorithms supported by the Job (e.g., FedAvg vs. FedProx) | Logical topology, exact per-client partitions, initialization and sampling policy | Overall and worst-client validation quality across paired seeds |
| Does shared congestion differ from per-client rate limits? | Independent `testbed.client_links` vs. a shared subnet `testbed.links` uplink | Client count, offered workload, training parameters and total nominal capacity | Per-client completion times, queueing delay and timeout rate |

See [Testbed reference](../../reference/experiment-configuration/testbed.md) for expressing shared bottlenecks, asymmetric uplinks, per-client links and scheduled outages.
