# Measurements and outputs

!!! note "Status: Planned"
    Automated telemetry, packet capture and artifact collection are **Planned**. See the [Outputs reference](../../reference/experiment-configuration/outputs.md) for exact field names and defaults.

Every Run records a **basic Run record** automatically (identities, timing, stop reason, resolved settings, seeds, software digests, input hashes, configured link schedules and saved file inventory). Use `outputs` to request additional network, machine and workload evidence.

## Selecting the right evidence for your question

| Research question | Recommended `outputs` | What to watch out for |
| --- | --- | --- |
| Does a hyperparameter improve model quality? | `outputs.fl` (`events`, `metrics`, `checkpoints`) | Request `checkpoints: "none"` if you only need metrics and want to save storage. |
| Does client scaling saturate CPU or RAM? | `outputs.metrics` + `outputs.fl.events` | Align infrastructure samples with round boundaries from `events.jsonl`. |
| Does an uplink cap or outage cause drops and stall rounds? | `outputs.links` + `outputs.fl.events` | Use a short interval such as `"1s"` on key links to capture short outages cleanly. |
| Collect benign traffic to build a flow dataset | `outputs.flows` + optional `outputs.pcap` + `outputs.ghosts` | Extract flows at one non-overlapping boundary (such as `servers`) to avoid double-counting. |
| Verify custom script behavior | `outputs.custom` (`logs`, `artifacts`) | Write files under `/run/portfl/output/artifacts/` so PORT-FL retains them after teardown. |

## Avoiding double-counting and budget surprises

- **Choose one capture boundary per connection:** Observing a connection at both the workstation subnet and the server subnet records the same flow twice. Pick the boundary that matches your study question and document what traffic is excluded.
- **Understand PCAP size caps:** Reaching `pcap.max_size` stops packet writes and marks PCAP collection `partial`, while flow extraction (`outputs.flows`) continues for the rest of the Run.
- **Remember workload outputs are opt-in retention, not instrumentation:** Setting `outputs.fl.metrics: true` retains metrics your Job emits; it cannot force a Job to compute validation metrics it does not implement.

**Next:** Review [Reproducibility](../reproducibility.md) and [Interpreting results](../interpreting-results.md), or explore the [Example studies](../examples/index.md).
