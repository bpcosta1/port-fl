# Hyperparameters

!!! info "Status: Proposal (Local Python exercise Available)"
    `portfl.json` and context injection are **Proposed** PORT-FL conventions - NVFLARE does not parse `portfl.json` natively. The [local Python exercise](#try-it-locally) is **Available** and runs today using Python 3 alone.

Comparing two learning rates should not require repackaging a model. In the [federated intrusion detection study](../../guide/examples/train-nids.md), one Job artifact runs both Variants while varying `learning_rate` and holding `num_rounds` and `local_epochs` fixed. Three pieces must agree:

| Location | Author | Responsibility |
| --- | --- | --- |
| `portfl.json` beside `meta.json` | Job author | Declares accepted parameter names, types, bounds and optional defaults |
| `workload.fl.parameters` in Experiment and Variants | Researcher | Supplies baseline values and per-Variant overrides |
| `parameters` in `/run/portfl/context.json` | PORT-FL at resolution time | Delivers validated effective values for Job code to read |

## 1. Declare settings in `portfl.json`

Download [portfl.json](../../examples/intrusion-detection/portfl.json). It travels with the Job artifact alongside NVFLARE's native `meta.json`.

```json
--8<-- "examples/intrusion-detection/portfl.json"
```

| Parameter | Consumed by | Meaning for this Job |
| --- | --- | --- |
| `num_rounds` | Server | Number of global rounds (default `10`). |
| `local_epochs` | Trainer | Local passes over client data per round (default `2`). |
| `learning_rate` | Trainer | Optimizer step size (required in every resolved Variant; no default). |

### Proposed validation rules

- Parameters form a flat map of named numeric settings (`integer` for whole JSON integers, `number` for finite JSON numbers). Booleans, strings and arrays are rejected. `minimum` and `maximum` bounds are inclusive.
- Parameters without a `default` must have a value after merging the Variant. Defaults themselves are validated against their own type and bounds.
- Unknown parameter names fail validation before provisioning so typos cannot silently fall back to defaults.
- Omit `parameters` for Jobs with fixed settings. Keep client counts, node placement and partition seeds in their dedicated top-level fields, not in `parameters`.
- Extended types (enums, strings, per-site overrides) are outside this initial contract.

## 2. Merge baseline, Variant and manifest defaults

Each Variant resolves independently with precedence: **Variant override > Experiment baseline > `portfl.json` default**. Under [RFC 7396 merge patch rules](../experiment-configuration/variants.md#merge-rules), setting a parameter to `null` removes the authored value so the manifest default applies (or fails validation if no default exists).

In [training.json](../../examples/intrusion-detection/training.json), `lower_rate` inherits `num_rounds: 20` from baseline, fills `local_epochs: 2` from `portfl.json`, and overrides `learning_rate: 0.0003`:

```json
{
  "parameters": {
    "num_rounds": 20,
    "local_epochs": 2,
    "learning_rate": 0.0003
  }
}
```

## Try it locally

Download [portfl.json](../../examples/intrusion-detection/portfl.json) and [training.json](../../examples/intrusion-detection/training.json) into one folder, or run Python 3 from `docs/examples/intrusion-detection` in a repository checkout:

```python
import json
import math
from pathlib import Path

rules = json.loads(Path("portfl.json").read_text())["parameters"]
study = json.loads(Path("training.json").read_text())
baseline = study["workload"]["fl"]["parameters"]


def resolve(overrides):
    authored = baseline | overrides
    unknown = authored.keys() - rules.keys()
    if unknown:
        raise ValueError(f"Unknown settings: {sorted(unknown)}")
    values = {}
    for key, rule in rules.items():
        value = authored.get(key)
        if value is None:
            value = rule.get("default")
        kinds = {"integer": (int,), "number": (int, float)}
        if type(value) not in kinds[rule["type"]]:
            raise ValueError(f"Missing or invalid {key}: {value!r}")
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError(f"Non-finite {key}")
        if not rule.get("minimum", -math.inf) <= value <= rule.get("maximum", math.inf):
            raise ValueError(f"Out of range {key}: {value}")
        values[key] = value
    return values


for name, patch in study["variants"].items():
    overrides = patch.get("workload", {}).get("fl", {}).get("parameters", {})
    print(name, resolve(overrides))
```

Expected output:

```text
baseline {'num_rounds': 20, 'local_epochs': 2, 'learning_rate': 0.001}
lower_rate {'num_rounds': 20, 'local_epochs': 2, 'learning_rate': 0.0003}
```

Try `resolve({"num_rounds": None})` to recover the manifest default (`10`), or `resolve({"learning_rate": 0})` to see the lower-bound validation error.

## 3. Read resolved settings inside the Job

Read `/run/portfl/context.json` before constructing server workflows or client optimizers:

```python
import json
from pathlib import Path


def load_parameters(path="/run/portfl/context.json"):
    return json.loads(Path(path).read_text())["parameters"]
```

```python
settings = load_parameters()
optimizer = make_optimizer(learning_rate=settings["learning_rate"])
for epoch in range(settings["local_epochs"]):
    train_one_epoch(optimizer)
```

Access required keys directly so a missing setting fails loudly instead of silently reverting to a hardcoded constant.

## 4. Adding a new hyperparameter to your Job

To expose a new parameter such as `batch_size`:

1. Add `"batch_size": { "type": "integer", "minimum": 1, "default": 64 }` under `parameters` in `portfl.json`.
2. Read `settings["batch_size"]` when building the data loader and log the effective batch size at startup.
3. Publish the updated Job as a new version and reference that version in **both** Variants.
4. Override only `batch_size` in your new comparison Variant and verify resolution locally before launching.

## 5. Verifying effective values

| Symptom | Check |
| --- | --- |
| `"0.001"` fails validation | Remove quotes so JSON supplies a number, not a string. |
| `learning_rtae` rejected as unknown | Check spelling and Job version against `portfl.json`. |
| Both Variants log the same optimizer value | Check for hardcoded constants, later config overrides or restored optimizer state. |
| Switching Jobs breaks a Variant | Revalidate inherited baseline parameters against the new Job manifest and clear obsolete keys with `null`. |
| Metrics differ despite identical parameters | Check partition hashes, model initialization, client selection and completed rounds. |
