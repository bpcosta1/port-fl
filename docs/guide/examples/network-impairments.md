# Network impairments

!!! note "Status: Planned"
    This study illustrates the planned PORT-FL workflow. Declarative link conditions, scheduled changes and link telemetry are not yet implemented.

## 1. Research question

How do (a) an isolated asymmetric upload bandwidth cap, (b) a compound degraded asymmetric uplink and (c) a scheduled congestion-and-outage sequence on a shared campus uplink affect FL round duration, recovery time and model convergence?

## 2. Hypothesis

- Capping only `campus_uplink` upload bandwidth (`asymmetric_campus_cap`) slows model upload phases for `trainer_1` and `trainer_2` while leaving global model broadcasts unaffected.
- Adding latency, jitter and packet loss (`degraded_asymmetric_campus`) further increases TCP retransmissions and round-time variance beyond the bandwidth cap alone.
- A scheduled 2-minute outage during congestion (`campus_congestion_and_outage`) causes campus trainers to stall or miss rounds until link recovery at `12m`.

## 3. Prerequisites

- Container execution environment (`runtime: "container"`) with an experimental network provider supporting shared subnet links, directional rate/delay/loss controls and live schedule updates.
- Packaged NVFLARE Job `artifact://jobs/cifar10-fedavg-v1` supporting 4 named clients and emitting round events and validation metrics.
- Dataset `dataset://cifar-10` and container environment `nvflare-pytorch:1.0.0`.

## 4. Experimental design

`trainer_1` and `trainer_2` share `campus_uplink` to `datacenter`, while `trainer_3` and `trainer_4` share `hospital_uplink`.

| Variant | What changes on `campus_uplink` | What this comparison can isolate |
| --- | --- | --- |
| `baseline` | Symmetric `100Mbps`, `10ms` latency, `0` loss | Reference condition |
| `asymmetric_campus_cap` | `forward.bandwidth: "10Mbps"`, `reverse.bandwidth: "100Mbps"` (latency `10ms` and loss `0` stay fixed) | **Isolated effect** of a 10 Mbps shared upload cap |
| `degraded_asymmetric_campus` | `10Mbps` / `100Mbps`, `30ms` latency, `5ms` jitter, `1%` forward loss, `0.1%` reverse loss | **Compound** realistic degraded asymmetric profile (cannot separate bandwidth from latency/jitter/loss alone) |
| `campus_congestion_and_outage` | Starts at `50Mbps`, degrades at `5m` (`5Mbps`, `100ms`, `5%` loss), disconnects `10m`-`12m` (`enabled: false`), restores degraded state at `12m`, recovers to `50Mbps` at `15m` | **Compound dynamic** congestion-plus-outage recovery behavior |

**Held fixed across all Variants:** 5 container nodes, `hospital_uplink` (`50Mbps`, `10ms`, `0` loss), Job URI, Dirichlet partition (`alpha: 0.5`, `partition.seed: 42`), `num_rounds: 30`, `local_epochs: 2`, `execution.seed: 42` and `cleanup_between_runs: "reset_workloads"`.

## 5. Configuration

Download [experiment.json](../../examples/network-conditions/experiment.json).

```json
--8<-- "examples/network-conditions/experiment.json"
```

## 6. Execution

1. Verify that the network provider supports directional conditions and live schedule changes before starting.
2. Run all four Variants across paired `execution.seed` values while holding `partition.seed: 42` constant.
3. Because `cleanup_between_runs` is `"reset_workloads"`, PORT-FL resets link conditions to their initial values before every Run and verifies effective link settings before restarting workloads.

## 7. Measurements

- **Link telemetry (`outputs.links`):** Per-direction throughput, bytes, packets and drops on `campus_uplink` and `hospital_uplink` sampled every `1s`.
- **Node metrics (`outputs.metrics`):** CPU, memory and network counters sampled every `5s`.
- **FL evidence (`outputs.fl`):** Round events and validation metrics (`checkpoints: "none"`).
- **Basic Run record:** Requested vs. actual timestamps for every scheduled link event, plus any unexecuted events if training finishes before `15m`.

## 8. Analysis

- Compare `baseline` vs. `asymmetric_campus_cap` to measure the pure upload-bandwidth bottleneck on `campus_uplink` (`forward` throughput saturation and drop counters).
- Compare `asymmetric_campus_cap` vs. `degraded_asymmetric_campus` to quantify the additional penalty introduced by delay, jitter and packet loss.
- For `campus_congestion_and_outage`, align `1s` link throughput/drop series against `events.jsonl` round timestamps around `5m`, `10m`, `12m` and `15m` to verify whether campus trainers rejoined cleanly or missed rounds.

## 9. Limitations

- `degraded_asymmetric_campus` and `campus_congestion_and_outage` intentionally change multiple network conditions together; use them to evaluate compound scenarios, not to attribute effects to a single impairment parameter.
- If training completes before `10m`, the scheduled outage will be recorded as unexecuted; adjust `num_rounds` or schedule offsets so events occur during active training.

## 10. Reproducibility

Preserve the Experiment JSON, container image digest, Job digest, Dirichlet partition hashes, actual applied schedule timestamps from the basic Run record, `1s` link telemetry archives and collection statuses for all Runs.
