# Custom Python scripts

!!! warning "Status: Proposal"
    Custom Python task execution (`workload.custom`) is a **Proposal**. See [Experiment resolution - Custom Python tasks](../../architecture/experiment-resolution.md#custom-python-tasks) for backend staging and lifecycle rules.

Use `workload.custom.tasks` to run custom Python 3 workloads - such as synthetic sensors, traffic generators, fault injectors or log producers - on named experimental nodes alongside or instead of FL and GHOSTS.

## Configuration contract

Each entry under `workload.custom.tasks.<task_name>` specifies a saved `.py` artifact, a declared target node and optional parameters:

```json
{
  "workload": {
    "custom": {
      "tasks": {
        "send_readings": {
          "script": "artifact://scripts/sensor.py",
          "node": "sensor_1",
          "parameters": {
            "collector_ip": "node://collector_1",
            "interval_seconds": 10
          }
        }
      }
    }
  }
}
```

- At least one task must be present when `workload.custom` is declared.
- Assign **at most one** custom task per node.
- The target node's container image or VM template must include Python 3 and any packages the script imports.

## Node IP resolution (`node://<node_name>`)

Before launching the task, PORT-FL recursively inspects all values inside `parameters` (including nested objects and arrays) and replaces any **complete string** matching `node://<node_name>` with that node's verified experimental IP address.

- Only complete string values are resolved. Keys, bare node names (`"collector_1"`) and substrings embedded inside larger strings (such as `"http://node://web1:443"`) are left unchanged - pass ports as separate fields.
- Every referenced node must exist in the resolved Variant.
- Resolving an IP grants no network permission; traffic must still satisfy `testbed.links` and `testbed.policy`.

## Runtime context and output paths

The node runner stages the script read-only, executes it with Python 3 and provides the uniform PORT-FL node directories:

| Path | Access | Contents |
| --- | --- | --- |
| `/run/portfl/context.json` | Read-only | `run_id`, `node_id`, `task`, `role`, `seed`, experimental endpoints and resolved `parameters` (`{}` if omitted). |
| `/run/portfl/output/events.jsonl` | Write | Optional newline-delimited timestamped JSON events. |
| `/run/portfl/output/artifacts/` | Write | Files retained by PORT-FL when `outputs.custom.artifacts` is `true` (default). |

For the sensor example above, if `collector_1` receives experimental IP `10.42.0.12`, `/run/portfl/context.json` includes:

```json
{
  "task": "send_readings",
  "node_id": "sensor_1",
  "parameters": {
    "collector_ip": "10.42.0.12",
    "interval_seconds": 10
  }
}
```

## Worked example (`synthetic_denials.py`)

In the [Enterprise network study](../../guide/examples/enterprise-network.md), `simulate_denials` runs [synthetic_denials.py](../../examples/enterprise-network/synthetic_denials.py) on `web1` with nested `node://win1` and `node://rmt1` references:

```python
--8<--
examples/enterprise-network/synthetic_denials.py
--8<--
```

Writing output under `/run/portfl/output/artifacts/` ensures PORT-FL collects `synthetic_denials.jsonl` before tearing down the VM. Standard output and error are retained separately when `outputs.custom.logs` is `true`.

## Exit codes and Run completion

- Under `stop_on: "workload_complete"`: if `workload.fl` is present, FL completion ends the Run; otherwise, **all** custom tasks must exit with status `0`.
- Under `stop_on: "max_duration"`: observation continues until `max_duration` even if custom tasks exit earlier.
- Any non-zero task exit fails the Run. Platform-initiated termination at Run end is recorded distinctly from script failure.
