# Enterprise network

!!! note "Status: Planned"
    This study illustrates the planned PORT-FL workflow combining FL, GHOSTS background traffic and custom Python scripts on VM nodes. Execution and VM network controls are not yet implemented.

## 1. Research question

On a segmented enterprise VM testbed carrying concurrent workstation traffic and synthetic access logs, how do (a) hierarchical aggregation, (b) an isolated 2-minute WAN outage on `collaborator_1_wan` and (c) a compound WAN degradation-and-outage sequence affect FL completion time and inter-subnet link traffic?

## 2. Hypothesis

- With `campus_agg` and `external_agg` placed on `fl_aggregation`, `hierarchical_fl` changes logical aggregation structure without reducing WAN traffic on `campus_fl_uplink` or collaborator links (confirming why aggregator placement matters).
- An isolated 2-minute outage on `collaborator_1_wan` (`centralized_fl_wan_outage`) stalls or drops `col_1_trainer` updates strictly during `10m`-`12m`, whereas adding 5-minute pre/post congestion (`centralized_fl_wan_degradation_and_outage`) extends round slowdowns across the `5m`-`15m` window.

## 3. Prerequisites

- Execution environment supporting `runtime: "vm"` (DIATEAM with HAPI), 11 concurrent VMs, explicit subnet routing, firewall policy enforcement, directional link controls, live link schedules and subnet PCAP capture.
- VM templates: `nvflare-pytorch:1.0.0`, `win11-ghosts:1.0.0`, `ubuntu-24.04-web:1.0.0` and `ubuntu-24.04-mail:1.0.0` (with Python 3 installed on `ubuntu-24.04-web:1.0.0`).
- Packaged NVFLARE Job `artifact://jobs/enterprise-fedavg-v1` supporting both `centralized` and `hierarchical` patterns.
- Custom script [synthetic_denials.py](../../examples/enterprise-network/synthetic_denials.py) registered as `artifact://scripts/synthetic_denials.py`.
- Four per-trainer datasets (`campus-trainer-1`, `campus-trainer-2`, `col-1-trainer`, `col-2-trainer`).

## 4. Experimental design

All four Variants deploy the **same 11 VMs** across 7 subnets (`campus_agg` and `external_agg` remain present and idle during centralized Variants so infrastructure stays constant).

| Variant | What varies | What this comparison isolates |
| --- | --- | --- |
| `centralized_fl` | Baseline links, centralized FL to `root_agg` | Reference condition |
| `hierarchical_fl` | `workload.fl.communication` switches to `hierarchical` with `campus_agg` and `external_agg` | **Isolated effect** of logical hierarchical aggregation under identical baseline links |
| `centralized_fl_wan_outage` | `collaborator_1_wan` disconnects from `10m` to `12m` (`enabled: false` -> `true`) with baseline bandwidth, latency, jitter and loss unchanged | **Isolated effect** of a 2-minute WAN outage |
| `centralized_fl_wan_degradation_and_outage` | `collaborator_1_wan` degrades at `5m` (`5Mbps`, `100ms`, `5%` loss), disconnects `10m`-`12m`, restores degraded state at `12m` and recovers at `15m` | **Compound** congestion-and-outage scenario |

**Held fixed:** All 11 VM allocations, 5 baseline links, firewall policy rules, 4 assigned trainer datasets, `num_rounds: 20`, GHOSTS `office_worker` profiles on `win1` and `rmt1`, `simulate_denials` custom script on `web1`, `execution.seed: 42` and `max_duration: "30m"`.

## 5. Configuration

Download [experiment.json](../../examples/enterprise-network/experiment.json) and [synthetic_denials.py](../../examples/enterprise-network/synthetic_denials.py).

??? example "Complete enterprise Experiment JSON"
    ```json
    --8<-- "examples/enterprise-network/experiment.json"
    ```

??? example "Custom script (`synthetic_denials.py`)"
    ```python
    --8<--
    examples/enterprise-network/synthetic_denials.py
    --8<--
    ```

Before launching `simulate_denials` on `web1`, PORT-FL resolves `node://win1` and `node://rmt1` to their experimental IP addresses in `/run/portfl/context.json`. The script writes six synthetic HTTP 403 records to `artifacts/synthetic_denials.jsonl` without generating network packets.

## 6. Execution

1. Confirm the firewall policy permits FL traffic between trainers, intermediate aggregators and `root_agg` (and inspect any PORT-FL policy warnings for hierarchical peer paths).
2. Run paired repetitions across all Variants you intend to compare, using `cleanup_between_runs: "teardown"` (default) to reset VM state cleanly.
3. Verify that `simulate_denials` exits cleanly and that GHOSTS activity occurs on both `win1` and `rmt1`.

## 7. Measurements

- **Link telemetry (`outputs.links`):** `1s` directional throughput, bytes, packets and drops on `campus_fl_uplink`, `collaborator_1_wan` and `collaborator_2_wan`.
- **Node metrics (`outputs.metrics`):** `1s` CPU, memory and network counters on `root_agg`, `campus_agg` and `external_agg`.
- **Subnet captures (`outputs.pcap`):** Packet captures across six experimental subnets.
- **Custom task outputs (`outputs.custom`):** Logs and `artifacts/synthetic_denials.jsonl`.

## 8. Analysis

- Compare `centralized_fl` vs. `hierarchical_fl` on aggregator CPU/RAM and completion time. Remember that `campus_agg` and `external_agg` sit on `fl_aggregation`, so trainer traffic still crosses `campus_fl_uplink` and the collaborator WAN links. To test **uplink bandwidth savings**, move `campus_agg` onto `campus_fl_trainers` and measure bytes at one consistent link boundary.
- Compare `centralized_fl` vs. `centralized_fl_wan_outage` to isolate pure outage disruption, then compare against `centralized_fl_wan_degradation_and_outage` to see the additional effect of pre- and post-outage congestion.
- Do not sum PCAP byte counts across multiple subnets along the same path; doing so counts the same packets multiple times.

## 9. Limitations

- GHOSTS background activity is stochastic and cannot be replayed bit-for-bit across Runs; treat it as background realism rather than a deterministic constant.
- `synthetic_denials.py` writes log entries locally and sends no HTTP requests, so those 403 records have no matching packets in `outputs.pcap`.
- Placing intermediate aggregators on `fl_aggregation` tests logical aggregation overhead, not WAN traffic reduction.

## 10. Reproducibility

Preserve `experiment.json`, `synthetic_denials.py` hash, all four VM template versions, Job digest, assigned dataset hashes, resolved `node://` IP mappings, actual link schedule timestamps, GHOSTS activity summaries and all output collection statuses.
