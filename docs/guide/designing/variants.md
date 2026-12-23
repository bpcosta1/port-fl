# Variants and comparisons

!!! note "Status: Planned"
    Automated Variant resolution and pre-launch diff flagging are **Planned**. See the [Variants reference](../../reference/experiment-configuration/variants.md) for RFC 7396 merge patch rules.

Variants let one Experiment file express a baseline and every alternative condition you want to compare against it, without duplicating the entire specification.

## Keep comparisons clean

1. **Always include an unchanged baseline.** Define one Variant as `{}` (for example, `"baseline": {}` or `"clients_10": {}`) so the baseline runs through the exact same resolution path as every alternative.
2. **Override one factor per Variant.** Every alternative merges independently onto the original baseline - never onto another Variant.
3. **Hold infrastructure constant when comparing algorithms or logical topologies.** If `centralized_fl` and `hierarchical_fl` run on an explicit testbed, declare the intermediate aggregator nodes in the baseline so both Variants provision identical VMs and links.
4. **Watch for compound interactions.** To test whether hierarchical aggregation helps *more* under a slow uplink than under a fast uplink, run a 2x2 factorial comparison (centralized + hierarchical under both fast and slow uplinks) rather than changing topology and uplink speed in the same Variant.

## Common override patterns

- **Override a single nested value:** Only specify the path to that key. Other sibling keys inside the same object are inherited automatically.
- **Remove a baseline setting:** Set the key to `null` in the Variant override (for example, `"pcap": null` disables packet capture, or `"num_rounds": null` falls back to the Job manifest's default).
- **Replace an array:** Arrays replace wholesale rather than appending. When overriding a link `schedule` or `outputs.pcap.subnets`, include the full desired array.
- **Switch FL pattern or dataset mode:** Changing `workload.fl.communication.pattern` replaces the whole `communication` object (repeat `server` on explicit testbeds). Switching between `datasets.source` and `datasets.assignments` replaces the whole `datasets` object.

**Next:** [Measurements and outputs](measurements-and-outputs.md).
