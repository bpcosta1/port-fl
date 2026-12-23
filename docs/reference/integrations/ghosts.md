# GHOSTS

!!! warning "Status: Proposal"
    The GHOSTS workload adapter and timeline rendering are **Proposals**.

[GHOSTS](https://cmu-sei.github.io/GHOSTS/core/client/) simulates realistic user behavior on workstation VMs through desktop and command-line applications. In PORT-FL, workstation VMs run GHOSTS clients against service VMs while PORT-FL observers capture packets or flows on the experimental network.

## Configuring workstation profiles

GHOSTS requires explicit VM nodes (`runtime: "vm"`). Each workstation template must include the GHOSTS client, the applications used by its handlers (such as a browser or mail client) and a valid user session.

```json
{
  "workload": {
    "ghosts": {
      "profiles": {
        "office_worker": {
          "activities": { "web": 0.7, "email": 0.3 },
          "targets": { "web": "web1", "email": "mail1" },
          "intensity": "medium"
        }
      },
      "nodes": {
        "win1": "office_worker",
        "rmt1": { "profile": "office_worker", "intensity": "low" }
      }
    }
  }
}
```

Activity weights express relative selection probabilities, not guaranteed packet ratios or request rates. Always inspect both GHOSTS activity records and observed network flows. See [Workloads reference - GHOSTS](../experiment-configuration/workloads.md#simulated-user-activity-workloadghosts) for all profile fields (`activities`, `targets`, `intensity`, `schedule`, `timeline`).

## Bringing a native GHOSTS timeline

A native GHOSTS `timeline.json` configures handlers directly (see the upstream [GHOSTS client guide](https://cmu-sei.github.io/GHOSTS/core/client/)). Because a GHOSTS client cannot consume a PORT-FL Experiment file directly, the PORT-FL adapter renders the profile or substitutes target placeholders into a supplied timeline:

```json
{
  "office_worker": {
    "timeline": "artifact://timelines/office-v1.json",
    "targets": { "web": "web1", "email": "mail1" }
  }
}
```

Placeholders such as `{{targets.web}}` resolve to the verified experimental IP address of `web1` before launch. Validate rendered timelines against the client version installed in your VM template and preserve hashes of both the source timeline and rendered configuration.

## Stop conditions

- **Standalone traffic capture:** Set `execution.stop_on: "max_duration"` for a fixed capture window (see [Capturing benign traffic](../../guide/examples/capture-traffic.md)).
- **Background traffic during FL training:** Set `execution.stop_on: "workload_complete"` so training completion ends the Run while keeping `max_duration` as a safety bound (see [Enterprise network](../../guide/examples/enterprise-network.md)).

## Troubleshooting

| Observation | First check |
| --- | --- |
| Client starts but produces no activity | Inspect active timeline, `schedule` window, handler logs, installed applications and active OS user session. |
| Activity appears in logs but no packets reach the service | Check resolved `targets` IP, service listening port, `testbed.policy.rules` order and service logs. |
| Requests succeed but flow table is empty | Check `outputs.flows.subnets`, capture window and provider capture capabilities. |
| Repeated Runs differ | GHOSTS activity is stochastic; compare timestamps, action counts and template versions, and freeze one capture artifact for downstream ML comparisons. |
