# Interpreting results

!!! note "Status: Planned"
    Automated Run evidence inventories and collection status tracking are **Planned**. Use this guide to design measurements and plan result analysis ahead of execution.

In a comparative study such as [federated intrusion detection](examples/train-nids.md), verify that both Variants used the same training split, model initialization and threshold calibration rule before comparing numbers. Report the numerator and denominator behind each rate, and keep timed-out Runs visible even if they produced no checkpoint.

## Check collection status first

A training Job can finish successfully while a packet capture stops early, or a capture can finish cleanly with zero observed packets. Inspect every requested output's collection status in the Run inventory before using it in analysis.

Distinguish stop reasons as well: reaching `max_duration` under `stop_on: "max_duration"` is the intended end of a fixed capture window; reaching `max_duration` under `stop_on: "workload_complete"` is a timeout.

| Collection status | Example | How to interpret it |
| --- | --- | --- |
| `complete` | The flow extractor covered the requested interval. | Verify that expected traffic actually occurred. A complete observation can still contain zero rows. |
| `partial` | A PCAP reached `pcap.max_size` halfway through the Run. | Use only the recorded interval and report the gap. Check flow coverage independently. |
| `unavailable` | The Job did not export a designated final checkpoint. | Keep the trial in the results and report that checkpoint evaluation was impossible. |
| `unsupported` | A requested metric or capture cannot be collected on the selected environment. | Resolve known incompatibilities before launch; record any discovered during execution. |
| `failed` | An exporter failed before saving usable data. | Inspect the collection error and preserve all other valid evidence from the Run. |

A packet saved with `pcap.snaplen` may contain only a truncated header/payload even when status is `complete`. For total traffic volume, use original packet lengths or interface/link byte counters. Never sum counters from multiple capture points along the same path, as doing so double-counts the same transfer.

## Compare like with like

Start every comparison with the **resolved settings** of the Runs being compared:

1. Verify application/Job digests, effective hyperparameters, dataset and partition hashes, seeds, node placement, runtime and resource budgets.
2. Compare requested link conditions, schedules and communication policies against observed paths, directions and actual schedule application timestamps.
3. Note any missing evidence or recorded infrastructure drift during a trial.

| Evidence | Source | What it helps establish |
| --- | --- | --- |
| Deployment inventory, experimental interfaces, observed link settings, schedule timestamps, interface counters, CPU/RAM telemetry and drift | PORT-FL infrastructure | Whether execution ran under the intended resource and network conditions |
| Validation scores, training progress, client selection, accepted updates and phase/round boundaries (`events.jsonl`) | Workload or adapter integration | How learning, participation or traffic activity progressed over time |
| Round- or phase-aligned system metrics and elapsed time to a target score | Run timing + infrastructure telemetry combined with workload events | Whether a Variant hit bottlenecks or reached target quality within the observation window |
| Output artifacts (checkpoints, PCAPs, flow datasets, custom logs) | Workload or observer outputs | Reusable evidence and candidate datasets for downstream Experiments |

## Watch for common confounding patterns

- **Wall-clock time vs. round count:** If two Variants reach the same accuracy after 20 rounds but one takes twice as long, the slowdown matters for any time-bounded deployment.
- **Stragglers and missed deadlines:** If a slow client misses round deadlines, inspect which clients actually contributed updates before attributing a model quality drop to bandwidth alone.
- **Protocol work equivalence:** Across different FL algorithms or communication patterns, confirm how much local computation one round represents and evaluate all models on the same held-out test set.
- **Spread and incomplete trials:** Report spread across paired repetitions (such as median and range, or mean and standard deviation) alongside timeout counts and any Runs that never reached the target metric.

See [Reproducibility](reproducibility.md) for the full checklist of artifacts and metadata to preserve alongside your analysis.
