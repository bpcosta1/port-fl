# Capturing benign traffic

!!! note "Status: Planned"
    This study is part 1 of a two-part workflow (continued in [Federated intrusion detection](train-nids.md)). Execution, VM traffic capture and Dataset Library publishing are **Planned**.

## 1. Research question

What benign network flow baseline is observed at internal servers during 30 minutes of simulated office and remote workstation activity?

## 2. Hypothesis

Running GHOSTS web and email profiles on office (`win1`) and remote (`rmt1`) workstations under a strict allowlist firewall produces clean, server-visible benign flow records suitable for freezing into a downstream NIDS training dataset.

## 3. Prerequisites

- Execution environment supporting `runtime: "vm"` (DIATEAM with HAPI), firewall policy enforcement, packet capture and flow extraction.
- VM templates: `win11-ghosts:1.0.0` (with GHOSTS client, browser, mail client and configured user session), `ubuntu-24.04-web:1.0.0` (HTTPS on port 443) and `ubuntu-24.04-mail:1.0.0` (mail service).
- See [GHOSTS integration reference](../../reference/integrations/ghosts.md) for workstation setup and troubleshooting.

## 4. Experimental design

This is a **single-variant** bounded capture Experiment (`variants.baseline: {}`).

| Node | Subnet | Role |
| --- | --- | --- |
| `win1` | `workstations` (`192.168.10.0/24`) | Simulated office worker (`office_worker` profile) |
| `rmt1` | `remote_workers` | Simulated remote worker (`office_worker` profile) |
| `web1` | `servers` | Internal HTTPS web service (port 443) |
| `mail1` | `servers` | Internal mail service |

**Key design controls:**

- Firewall rules allow `workstations` and `remote_workers` to reach `web1` on port `443` and `mail1` on all ports, followed by a trailing `deny any -> any` rule.
- Flows are extracted **only on `servers`** so each client-server connection is recorded once rather than double-counted at both workstation and server subnets.
- `stop_on: "max_duration"` with `max_duration: "30m"` enforces a fixed 30-minute capture window.

## 5. Configuration

Download [capture.json](../../examples/intrusion-detection/capture.json).

```json
--8<-- "examples/intrusion-detection/capture.json"
```

## 6. Execution

1. Confirm both workstations have working service reachability and active user sessions.
2. Run the single `baseline` Variant for the full `30m` capture window.
3. Inspect GHOSTS activity logs alongside observed flows immediately after completion; if either workstation generated no traffic, diagnose using [GHOSTS troubleshooting](../../reference/integrations/ghosts.md#troubleshooting).

## 7. Measurements

- **Flows (`outputs.flows`):** Parquet flow table extracted on `servers` with `active_timeout: "60s"` and `idle_timeout: "15s"`. Continues even if the PCAP cap is hit.
- **Packet capture (`outputs.pcap`):** Packets across all subnets capped at `max_size: "2Gi"`.
- **GHOSTS evidence (`outputs.ghosts`):** Activity records and client logs from `win1` and `rmt1`.

## 8. Analysis and dataset preparation handoff

Before treating the extracted Parquet file as benign training data, perform these researcher-owned verification and preparation steps:

1. Confirm both `win1` and `rmt1` generated successful web and mail interactions matching observed server flows and service logs.
2. Inspect capture coverage, gaps, duplicate observations and unexpected endpoints. Exclude management traffic and investigate unexplained records before assigning a benign label.
3. Apply a chronological, session-preserving split across the 30-minute window:
    - **0-20 min:** Training split (publish manually to the Dataset Library as e.g. `dataset://ghosts-traffic/benign-train-v1`).
    - **20-25 min:** Calibration split (for choosing anomaly thresholds outside training).
    - **25-30 min:** Test split (for estimating false-positive rates after fixing thresholds).
    - Drop sessions crossing split boundaries and record how many rows were removed.
4. Select consistent numeric features (such as duration, packet count and byte count), remove endpoint identifiers from model inputs and fit any feature scaler on the training split alone.

!!! warning "Manual publishing boundary"
    `outputs.flows` produces a Run artifact only. PORT-FL does not automatically split, label or publish `dataset://ghosts-traffic/benign-train-v1`.

## 9. Limitations

- Observing only `servers` captures service traffic reaching that subnet and excludes any local or blocked workstation traffic that never reaches `servers`.
- GHOSTS activity is stochastic; `execution.seed: 42` cannot guarantee identical captures across Runs. Reuse the frozen dataset artifact across all downstream training Variants.
- Benign captures alone cannot measure attack detection recall.

## 10. Reproducibility

Preserve `capture.json`, the source Run ID, all VM template versions, GHOSTS client and profile versions, capture point and flow extractor settings (`active_timeout`, `idle_timeout`), row counts removed at split boundaries, fitted scaler artifact, and SHA-256 hashes of the raw capture plus the training, calibration and test splits.

**Next part:** [Federated intrusion detection](train-nids.md).
