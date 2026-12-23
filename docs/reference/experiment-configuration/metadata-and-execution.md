# Metadata and execution

!!! warning "Status: Proposal"
    Fields and defaults below define the proposed `metadata` and `execution` top-level sections.

## `metadata`

Identifies the study and its scientific intent.

| Field | Required | Type | Description | Example |
| --- | --- | --- | --- | --- |
| `metadata.name` | Yes | String | Short machine-friendly identifier for the Experiment. | `"client-scaling"` |
| `metadata.title` | Yes | String | Human-readable title displayed in the console and reports. | `"Compare 10, 50 and 100 training clients"` |
| `metadata.research_question` | No | String | Plain-language question the comparison is designed to answer. | `"How does client count affect round time?"` |

## `execution`

Controls how long each Run executes, how randomness is seeded and what happens to deployed infrastructure afterward.

| Field | Required | Type | Default | Description |
| --- | --- | --- | --- | --- |
| `execution.stop_on` | Yes | `"workload_complete"` \| `"max_duration"` | None | `"workload_complete"` stops when the FL Job finishes (or, if no FL module is present, when all custom tasks succeed). `"max_duration"` runs for the full window (required for traffic capture studies). |
| `execution.max_duration` | Yes | Duration string | None | Hard upper bound on every Run (for example `"30m"`, `"1h"`, `"2h"`), enforced even when `stop_on` is `"workload_complete"`. |
| `execution.seed` | No | Integer (`0` to `4294967295`) | Generated per Run | Default random seed for platform-managed choices and `/run/portfl/context.json`. Zero is a valid seed. |
| `execution.cleanup_between_runs` | No | `"teardown"` \| `"reset_workloads"` \| `"keep"` | `"teardown"` | Controls Deployment disposal or reuse between Runs. |

### Cleanup policies

- **`"teardown"` (default):** Releases all Deployment-owned compute and networking resources after output collection finishes so every Run starts on fresh infrastructure. This is the default because it provides the strongest isolation between trials.
- **`"reset_workloads"`:** Retains compatible infrastructure across Runs while stopping workloads, clearing ephemeral workload state and resetting and re-verifying initial network link conditions before the next Run.
- **`"keep"`:** Retains the Deployment after the Run finishes for post-run inspection. Explicit teardown is required later to release allocations.

### Random seeds

If `execution.seed` is omitted, PORT-FL generates and persists a seed once per Run before preparing data splits. Retrying a failed Run reuses its recorded seed; starting a new Run with no explicit seed draws a new value.

| Setting | Range | What it controls |
| --- | --- | --- |
| `execution.seed` | `0`..`4294967295` | Default seed for platform-managed random choices and the `seed` field supplied in `/run/portfl/context.json`. Applications must read and apply it explicitly. |
| `workload.fl.datasets.partition.seed` | `0`..`4294967295` | Optional override for dataset partitioning only. Takes priority over `execution.seed` for the data split without changing the `seed` passed in `context.json`. |

For example, in [intrusion-detection/training.json](../../examples/intrusion-detection/training.json), `execution.seed` is `17` while `partition.seed` is `42`. Changing only `execution.seed` varies training randomness across repetitions while keeping every client's data split identical.

A seed does not guarantee bit-for-bit deterministic GHOSTS user activity, OS scheduling or network timing. See [Reproducibility](../../guide/reproducibility.md).
