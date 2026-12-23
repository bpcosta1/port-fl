# Reproducibility

!!! note "Status: Planned"
    Reproducibility pinning, automated partition hashing and drift recording are **Planned** platform capabilities. The experimental design practices on this page apply immediately when authoring studies and analyzing results.

A comparative FL experiment is only as trustworthy as the controls holding non-target factors fixed. This guide explains how PORT-FL is designed to support reproducible studies - and which sources of variation researchers must still manage explicitly.

## 1. Separate training randomness from data-split randomness

PORT-FL distinguishes two random seeds:

| Seed | Scope | When to change it |
| --- | --- | --- |
| `execution.seed` | Default seed for platform-managed random choices and the `seed` passed to every node in `/run/portfl/context.json`. | Hold fixed within a paired comparison; vary across repeated pairs (e.g., `17`, `29`, `41`) to measure run-to-run spread. |
| `workload.fl.datasets.partition.seed` | Overrides `execution.seed` for dataset partitioning only. | Hold fixed when you want every repetition to train on the exact same client data split while varying training initialization and shuffling. |

If `execution.seed` is omitted, PORT-FL generates and records a fresh seed per Run. Always set `execution.seed` explicitly in comparative studies so both Variants receive the same starting value.

!!! warning "Seeds must be consumed by your code"
    Passing `seed` in `/run/portfl/context.json` does not automatically seed PyTorch, NumPy, Python's `random` module or NVFLARE's client sampler. Your NVFLARE Job or custom Python script must read `seed` from the context before model initialization and data loading, and log which random generators it seeded.

## 2. Isolate one factor per comparison

Before launching a comparison, inspect the resolved diff between each Variant and the baseline. A valid causal claim requires changing **one independent factor** at a time:

- **Population changes (`clients`):** Changing client count from 10 to 50 also changes total compute budget and samples per client (under a shared dataset). State explicitly whether you hold total dataset size or per-client dataset size constant.
- **Network changes (`links`):** Changing bandwidth, latency, jitter and packet loss together tests a *compound network profile*, not the isolated effect of bandwidth alone. If you want to isolate an asymmetric upload cap or a 2-minute outage, create a Variant that modifies only that single parameter (see [Network impairments](examples/network-impairments.md) and [Enterprise network](examples/enterprise-network.md)).
- **Topology changes (`communication.pattern`):** When comparing centralized vs. hierarchical aggregation on an explicit testbed, declare the intermediate aggregator nodes in the baseline and leave them idle during centralized training so total node count and baseline links stay identical.

## 3. Control infrastructure reuse between Runs

Use `execution.cleanup_between_runs` to match the isolation level your study needs:

| Policy | Behavior between Runs | Reproducibility trade-off |
| --- | --- | --- |
| `"teardown"` *(default)* | Releases all Deployment-owned compute and networking resources after artifact collection. | Highest isolation; eliminates residual state, at the cost of provisioning time. |
| `"reset_workloads"` | Stops workloads, clears ephemeral workload state and re-verifies initial link conditions on the existing Deployment. | Faster repetitions on identical node placement; confirm no persistent state leaks between Runs. |
| `"keep"` | Retains the Deployment after the Run finishes for post-run inspection. | Useful for debugging; manually reset or tear down before running formal comparisons. |

## 4. Pair repetitions and interleave Variant order

Single Runs rarely tell the whole story on shared hosts or emulated networks.

1. Choose a set of explicit seeds before looking at test results (for example, 3 or 5 seeds).
2. Run both Variants under each seed to form paired trials.
3. Alternate Variant execution order (for example, `A, B, B, A`) on shared infrastructure to detect host-load or time-of-day drift.
4. Keep failed Runs, timeouts and incomplete trials visible in your final report rather than silently discarding them.

## 5. Understand the limits of determinism

Even with identical resolved settings, pinned digests and matching seeds, real distributed systems still exhibit non-determinism:

- **Simulated user activity (`workload.ghosts`):** GHOSTS actions depend on browser, mail client and OS scheduling timing. For downstream ML comparisons, capture traffic once, inspect it, freeze the prepared dataset version and reuse that immutable dataset across all training Variants.
- **Network timing and host scheduling:** Packet arrival order, TCP retransmissions, asynchronous client stragglers and container/VM host contention can shift round boundaries.
- **Hardware and GPU kernels:** Non-deterministic CUDA reductions or differing CPU architectures can cause small numerical divergence.

Because exact bit-for-bit replay is not always possible, PORT-FL emphasizes **observable comparability**: recording what actually happened (host placement, image digests, partition hashes, applied link schedules and drift) alongside the intended configuration.

## 6. Publication and thesis reproducibility checklist

When documenting a study for a paper, thesis or GECAD technical report, archive and report:

- [ ] Original Experiment file (JSON or YAML) and exact Variant names evaluated.
- [ ] Run IDs for every trial (including timeouts and failed Runs).
- [ ] Container image digests or VM template versions for every node role.
- [ ] Packaged Job artifact URI, digest and `portfl.json` manifest hash (plus resolved hyperparameters).
- [ ] Dataset version URIs, split strategy, `partition.seed` and per-client partition hashes.
- [ ] `execution.seed` values, repetition count and Variant execution order.
- [ ] Cleanup policy (`teardown`, `reset_workloads` or `keep`) and whether Deployments were reused.
- [ ] Observed link conditions, applied schedule timestamps and any recorded infrastructure drift.
- [ ] Output collection statuses (`complete`, `partial`, `unavailable`, `unsupported`, `failed`) for every artifact cited.
