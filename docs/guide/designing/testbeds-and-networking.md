# Testbeds and network conditions

!!! note "Status: Planned"
    Declarative testbed provisioning and network impairment control are **Planned**. See the [Testbed reference](../../reference/experiment-configuration/testbed.md) for complete field rules and validation checks.

A testbed defines the machines, subnets, links and firewall rules your study runs on. Provide only as much infrastructure detail as your research question requires.

## Choosing a testbed authoring style

| Research need | Recommended style |
| --- | --- |
| FL-only study with standard containers and unconstrained network | Omit `testbed` completely; pass a count in `workload.fl.clients`. |
| FL-only study with custom CPU/RAM/storage, VMs or independent per-client link limits | Provide `testbed.defaults` (and optional `testbed.client_links`) with a client count. |
| Shared subnet uplinks, multi-site placement, GHOSTS, custom scripts or firewall rules | Declare `testbed.subnets`, `testbed.nodes`, and optional `testbed.links` and `testbed.policy`. |

## Shared bottlenecks vs. independent client links

One of the most important modeling choices in networked FL is whether clients **compete** for capacity or have **separate** access pipes:

- Use **`testbed.links`** between declared subnets when multiple clients share a single site gateway (for example, `trainer_1` and `trainer_2` on `campus` sharing a single 10 Mbps `campus_uplink`).
- Use **`testbed.client_links`** on a generated FL testbed when each trainer has its own independent access link (for example, 100 edge devices each on a separate 10 Mbps residential connection).

Mixing up these two models changes the total available bandwidth and answers a different research question.

## Designing clean network comparisons

PORT-FL supports symmetric conditions (`bandwidth`, `latency`, `jitter`, `loss`, `enabled`), asymmetric overrides (`forward` from `from -> to`, `reverse` from `to -> from`) and chronological `schedule` events timed from workload start.

When designing network Variants:

1. **Keep isolated tests separate from compound scenarios.** If your hypothesis is about upload bandwidth alone, override only `forward.bandwidth` and leave latency, jitter and loss equal to the baseline. Label multi-factor profiles (bandwidth + latency + jitter + loss) explicitly as compound scenarios.
2. **Remember that scheduled changes are cumulative.** Re-enabling a link (`enabled: true`) restores the link using whatever conditions were active before the outage, unless you also reset `bandwidth`, `latency` and `loss` at a later timestamp.
3. **Place aggregators intentionally.** To test whether hierarchical aggregation reduces traffic on a constrained site uplink, place the intermediate aggregator on the trainers' side of that link - not in the central datacenter.
4. **Verify firewall rules.** Rules in `testbed.policy.rules` evaluate top-to-bottom and allow unmatched traffic by default unless you place a trailing deny-all rule (`{ "action": "deny", "from": "any", "to": "any" }`).

**Next:** [Datasets and partitioning](datasets.md).
