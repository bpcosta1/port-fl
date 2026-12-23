"""Validate PORT-FL documentation examples, embedded exercises and built HTML anchors."""

from __future__ import annotations

import argparse
import copy
import json
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlsplit

DURATION_RE = re.compile(r"^(\d+)(ms|s|m|h)$")
DURATION_UNIT_SECONDS = {"ms": 0.001, "s": 1.0, "m": 60.0, "h": 3600.0}
MAX_SEED = 4_294_967_295
VALID_STOP_ON = {"workload_complete", "max_duration"}
VALID_CLEANUP = {"teardown", "reset_workloads", "keep"}


def parse_duration_seconds(value: str, context: str) -> float:
    match = DURATION_RE.match(value)
    if not match:
        raise ValueError(f"{context}: invalid duration {value!r}")
    amount = int(match.group(1))
    if amount <= 0:
        raise ValueError(f"{context}: duration must be positive, got {value!r}")
    return amount * DURATION_UNIT_SECONDS[match.group(2)]


def merge_patch(base: Any, patch: Any) -> Any:
    """RFC 7396 JSON Merge Patch without mutating base."""
    if not isinstance(patch, dict):
        return copy.deepcopy(patch)
    result = copy.deepcopy(base) if isinstance(base, dict) else {}
    for key, value in patch.items():
        if value is None:
            result.pop(key, None)
        else:
            result[key] = merge_patch(result.get(key), value)
    return result


def apply_variant(baseline: dict[str, Any], patch: dict[str, Any]) -> dict[str, Any]:
    """Resolve one Variant against baseline, honoring communication/datasets replacement rules."""
    resolved = merge_patch(baseline, patch)

    base_fl = baseline.get("workload", {}).get("fl", {})
    patch_fl = patch.get("workload", {}).get("fl", {})

    if isinstance(patch_fl, dict):
        patch_comm = patch_fl.get("communication")
        if (
            isinstance(patch_comm, dict)
            and "pattern" in patch_comm
            and patch_comm["pattern"] != base_fl.get("communication", {}).get("pattern")
        ):
            resolved["workload"]["fl"]["communication"] = copy.deepcopy(patch_comm)

        patch_ds = patch_fl.get("datasets")
        if isinstance(patch_ds, dict):
            base_ds = base_fl.get("datasets", {})
            switching_mode = ("source" in patch_ds and "assignments" in base_ds) or (
                "assignments" in patch_ds and "source" in base_ds
            )
            if switching_mode:
                resolved["workload"]["fl"]["datasets"] = copy.deepcopy(patch_ds)

    return resolved


def validate_no_cycles(links: dict[str, Any], subnets: set[str], label: str) -> None:
    seen_pairs: set[frozenset[str]] = set()
    adjacency: dict[str, set[str]] = {s: set() for s in subnets}

    for link_name, link in links.items():
        src = link.get("from")
        dst = link.get("to")
        if src not in subnets or dst not in subnets:
            raise ValueError(
                f"{label}: link {link_name!r} references unknown subnet ({src!r} -> {dst!r})"
            )
        if src == dst:
            raise ValueError(f"{label}: self-link {link_name!r} on subnet {src!r}")
        pair = frozenset((src, dst))
        if pair in seen_pairs:
            raise ValueError(
                f"{label}: duplicate parallel link {link_name!r} between {src!r} and {dst!r}"
            )
        seen_pairs.add(pair)
        adjacency[src].add(dst)
        adjacency[dst].add(src)

    visited: set[str] = set()

    def dfs(node: str, parent: str | None) -> None:
        visited.add(node)
        for neighbor in adjacency[node]:
            if neighbor == parent:
                continue
            if neighbor in visited:
                raise ValueError(
                    f"{label}: cyclic link topology involving {neighbor!r}"
                )
            dfs(neighbor, node)

    for subnet in subnets:
        if subnet not in visited:
            dfs(subnet, None)


def validate_schedule(
    schedule: list[dict[str, Any]], max_duration_s: float, label: str
) -> None:
    prev = 0.0
    for index, event in enumerate(schedule):
        at_s = parse_duration_seconds(event["at"], f"{label}.schedule[{index}].at")
        if at_s <= prev:
            raise ValueError(
                f"{label}.schedule[{index}]: timestamps must be strictly increasing ({event['at']!r})"
            )
        if at_s >= max_duration_s:
            raise ValueError(
                f"{label}.schedule[{index}]: timestamp {event['at']!r} must be < max_duration"
            )
        prev = at_s


def collect_node_refs(value: Any, path: str = "") -> list[tuple[str, str]]:
    refs: list[tuple[str, str]] = []
    if isinstance(value, str) and value.startswith("node://"):
        refs.append((path, value.removeprefix("node://")))
    elif isinstance(value, dict):
        for k, v in value.items():
            refs.extend(collect_node_refs(v, f"{path}.{k}" if path else k))
    elif isinstance(value, list):
        for i, item in enumerate(value):
            refs.extend(collect_node_refs(item, f"{path}[{i}]"))
    return refs


def validate_resolved_experiment(doc: dict[str, Any], label: str) -> None:
    for required in ("metadata", "execution", "workload", "variants"):
        if required not in doc:
            raise ValueError(f"{label}: missing required section {required!r}")

    metadata = doc["metadata"]
    if not metadata.get("name") or not metadata.get("title"):
        raise ValueError(f"{label}: metadata.name and metadata.title are required")

    execution = doc["execution"]
    if execution.get("stop_on") not in VALID_STOP_ON:
        raise ValueError(
            f"{label}: invalid execution.stop_on {execution.get('stop_on')!r}"
        )
    max_duration_s = parse_duration_seconds(
        execution["max_duration"], f"{label}.execution.max_duration"
    )
    if "seed" in execution:
        seed = execution["seed"]
        if type(seed) is not int or not (0 <= seed <= MAX_SEED):
            raise ValueError(f"{label}: invalid execution.seed {seed!r}")
    if (
        "cleanup_between_runs" in execution
        and execution["cleanup_between_runs"] not in VALID_CLEANUP
    ):
        raise ValueError(
            f"{label}: invalid cleanup_between_runs {execution['cleanup_between_runs']!r}"
        )

    testbed = doc.get("testbed", {})
    explicit = any(k in testbed for k in ("subnets", "nodes", "links"))
    if "client_links" in testbed and explicit:
        raise ValueError(
            f"{label}: testbed.client_links cannot be combined with explicit subnets/nodes/links"
        )

    subnets = set(testbed.get("subnets", {}).keys())
    nodes = testbed.get("nodes", {})
    node_names = set(nodes.keys())
    links = testbed.get("links", {})
    link_names = set(links.keys())

    default_runtime = testbed.get("defaults", {}).get("runtime")
    runtimes_used: set[str] = set()
    for node_name, node_cfg in nodes.items():
        subnet = node_cfg.get("subnet")
        if subnet not in subnets:
            raise ValueError(
                f"{label}: node {node_name!r} references unknown subnet {subnet!r}"
            )
        rt = node_cfg.get("runtime", default_runtime)
        if rt:
            runtimes_used.add(rt)
    if len(runtimes_used) > 1:
        raise ValueError(
            f"{label}: mixed runtimes in one Deployment: {sorted(runtimes_used)}"
        )

    if links:
        validate_no_cycles(links, subnets, label)
        for link_name, link_cfg in links.items():
            if "schedule" in link_cfg:
                validate_schedule(
                    link_cfg["schedule"], max_duration_s, f"{label}.links.{link_name}"
                )

    if "client_links" in testbed and "schedule" in testbed["client_links"]:
        validate_schedule(
            testbed["client_links"]["schedule"], max_duration_s, f"{label}.client_links"
        )

    workload = doc["workload"]
    if not workload:
        raise ValueError(f"{label}: workload must declare at least one module")
    if set(workload.keys()) - {"fl"} and not explicit:
        raise ValueError(
            f"{label}: non-FL or mixed workloads require an explicit testbed"
        )

    if "fl" in workload:
        fl = workload["fl"]
        if not fl.get("job", "").startswith("artifact://"):
            raise ValueError(f"{label}: workload.fl.job must be an artifact:// URI")
        comm = fl.get("communication", {})
        pattern = comm.get("pattern", "centralized")
        clients = fl.get("clients")
        if explicit:
            server = comm.get("server")
            if server not in node_names:
                raise ValueError(
                    f"{label}: communication.server {server!r} not in testbed.nodes"
                )
            if not isinstance(clients, list):
                raise ValueError(
                    f"{label}: explicit FL testbed requires list of trainer names"
                )
            if any(c not in node_names for c in clients):
                raise ValueError(
                    f"{label}: workload.fl.clients references unknown node"
                )
            if pattern == "hierarchical":
                aggs = comm.get("aggregators", {})
                grouped: list[str] = []
                for agg_name, agg_cfg in aggs.items():
                    if agg_name not in node_names:
                        raise ValueError(
                            f"{label}: aggregator {agg_name!r} not in testbed.nodes"
                        )
                    grouped.extend(agg_cfg.get("clients", []))
                if sorted(grouped) != sorted(clients):
                    raise ValueError(
                        f"{label}: hierarchical aggregator groups must partition clients exactly"
                    )
        else:
            if type(clients) is not int or clients <= 0:
                raise ValueError(
                    f"{label}: generated FL testbed requires positive int clients"
                )
            if pattern == "hierarchical":
                aggs = comm.get("aggregators")
                if isinstance(aggs, dict):
                    total = sum(g["clients"] for g in aggs.values())
                    if total != clients:
                        raise ValueError(
                            f"{label}: aggregator group counts ({total}) != clients ({clients})"
                        )
                elif not (type(aggs) is int and 1 <= aggs <= clients):
                    raise ValueError(f"{label}: invalid generated aggregators {aggs!r}")

        ds = fl.get("datasets")
        if isinstance(ds, dict) and "source" in ds and "assignments" in ds:
            raise ValueError(
                f"{label}: datasets cannot set both source and assignments"
            )

    if "ghosts" in workload:
        ghosts = workload["ghosts"]
        profiles = set(ghosts.get("profiles", {}).keys())
        for node_name, assignment in ghosts.get("nodes", {}).items():
            if node_name not in node_names:
                raise ValueError(
                    f"{label}: ghosts node {node_name!r} not in testbed.nodes"
                )
            profile_name = (
                assignment["profile"] if isinstance(assignment, dict) else assignment
            )
            if profile_name not in profiles:
                raise ValueError(
                    f"{label}: ghosts node {node_name!r} uses unknown profile {profile_name!r}"
                )

    if "custom" in workload:
        tasks = workload["custom"].get("tasks", {})
        if not tasks:
            raise ValueError(f"{label}: workload.custom.tasks must not be empty")
        assigned_nodes: set[str] = set()
        for task_name, task_cfg in tasks.items():
            target = task_cfg.get("node")
            if target not in node_names:
                raise ValueError(
                    f"{label}: custom task {task_name!r} targets unknown node {target!r}"
                )
            if target in assigned_nodes:
                raise ValueError(
                    f"{label}: multiple custom tasks assigned to node {target!r}"
                )
            assigned_nodes.add(target)
            for ref_path, ref_node in collect_node_refs(task_cfg.get("parameters", {})):
                if ref_node not in node_names:
                    raise ValueError(
                        f"{label}: custom task {task_name!r} parameter {ref_path} references unknown node {ref_node!r}"
                    )

    outputs = doc.get("outputs", {})
    for mod in ("fl", "ghosts", "custom"):
        if mod in outputs and mod not in workload:
            raise ValueError(f"{label}: outputs.{mod} requires workload.{mod}")
    for cap in ("pcap", "flows"):
        if cap in outputs and "subnets" in outputs[cap]:
            unknown = set(outputs[cap]["subnets"]) - subnets
            if unknown:
                raise ValueError(
                    f"{label}: outputs.{cap}.subnets has unknown subnets {sorted(unknown)}"
                )
    if "metrics" in outputs and "nodes" in outputs["metrics"]:
        unknown = set(outputs["metrics"]["nodes"]) - node_names
        if unknown:
            raise ValueError(
                f"{label}: outputs.metrics.nodes has unknown nodes {sorted(unknown)}"
            )
    if "links" in outputs:
        if not link_names and "client_links" not in testbed:
            raise ValueError(
                f"{label}: outputs.links requested but no links are defined"
            )
        if "names" in outputs["links"]:
            unknown = set(outputs["links"]["names"]) - link_names
            if unknown:
                raise ValueError(
                    f"{label}: outputs.links.names has unknown links {sorted(unknown)}"
                )


def validate_examples(docs_dir: Path) -> int:
    examples_dir = docs_dir / "examples"
    json_files = sorted(examples_dir.rglob("*.json"))
    if not json_files:
        raise RuntimeError(f"No JSON examples found under {examples_dir}")

    for path in json_files:
        data = json.loads(path.read_text(encoding="utf-8"))
        if path.name == "portfl.json":
            if "parameters" not in data:
                raise ValueError(f"{path}: portfl.json missing 'parameters'")
            continue

        rel = str(path.relative_to(docs_dir))
        variants = data.get("variants")
        if not isinstance(variants, dict) or not variants:
            raise ValueError(f"{rel}: must define at least one variant")
        if len(variants) > 1 and "seed" not in data.get("execution", {}):
            raise ValueError(
                f"{rel}: multi-variant study should declare an explicit execution.seed"
            )

        for variant_name, patch in variants.items():
            resolved = apply_variant(data, patch)
            validate_resolved_experiment(resolved, f"{rel}[{variant_name}]")

    return len(json_files)


def validate_hyperparameter_exercise(docs_dir: Path) -> None:
    page = docs_dir / "reference" / "integrations" / "hyperparameters.md"
    text = page.read_text(encoding="utf-8")
    section = text.split("## Try it locally", 1)[1]
    code = section.split("```python", 1)[1].split("```", 1)[0]

    harness = (
        code
        + "\nassert resolve({}) == {'num_rounds': 20, 'local_epochs': 2, 'learning_rate': 0.001}\n"
        + "assert resolve({'learning_rate': 0.0003}) == {'num_rounds': 20, 'local_epochs': 2, 'learning_rate': 0.0003}\n"
        + "assert resolve({'num_rounds': None})['num_rounds'] == 10\n"
        + "try:\n"
        + "    resolve({'learning_rate': 0})\n"
        + "except ValueError:\n"
        + "    pass\n"
        + "else:\n"
        + "    raise AssertionError('Expected ValueError for learning_rate=0')\n"
    )

    example_dir = docs_dir / "examples" / "intrusion-detection"
    result = subprocess.run(
        [sys.executable, "-c", harness],
        cwd=example_dir,
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"Hyperparameter exercise failed:\n{result.stdout}\n{result.stderr}"
        )


def validate_no_em_dashes(docs_dir: Path) -> None:
    offenders: list[str] = []
    for ext in ("*.md", "*.json", "*.py"):
        for path in sorted(docs_dir.rglob(ext)):
            content = path.read_text(encoding="utf-8")
            if "\u2014" in content:
                offenders.append(str(path))
    if offenders:
        raise ValueError(f"Em dashes (U+2014) found in: {', '.join(offenders)}")


class AnchorParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: set[str] = set()
        self.hrefs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        element_id = attr_map.get("id")
        if element_id:
            self.ids.add(element_id)
        href = attr_map.get("href")
        if href:
            self.hrefs.append(href)


def validate_built_site(docs_dir: Path, site_dir: Path) -> tuple[int, int]:
    pages: dict[str, set[str]] = {}
    links: list[tuple[str, str]] = []

    for html_path in sorted(site_dir.rglob("*.html")):
        route = "/" + str(html_path.relative_to(site_dir)).removesuffix("index.html")
        parser = AnchorParser()
        parser.feed(html_path.read_text(encoding="utf-8"))
        pages[route] = parser.ids
        for href in parser.hrefs:
            links.append((route, href))

    bad_anchors: list[tuple[str, str]] = []
    for route, href in links:
        if route == "/404.html":
            continue
        parsed = urlsplit(urljoin(route, href))
        if parsed.scheme or parsed.netloc:
            continue
        if parsed.fragment and parsed.fragment not in pages.get(parsed.path, set()):
            bad_anchors.append((route, href))

    if bad_anchors:
        preview = "; ".join(f"{r} -> {h}" for r, h in bad_anchors[:10])
        raise ValueError(f"Broken internal anchors ({len(bad_anchors)}): {preview}")

    checked_downloads = 0
    for src in sorted((docs_dir / "examples").rglob("*")):
        if not src.is_file():
            continue
        built = site_dir / src.relative_to(docs_dir)
        if not built.is_file():
            raise ValueError(f"Missing downloadable example in built site: {built}")
        if built.read_bytes() != src.read_bytes():
            raise ValueError(f"Built downloadable differs from source: {built}")
        checked_downloads += 1

    return len(pages), checked_downloads


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--docs-dir", type=Path, default=Path("docs"), help="Path to docs/ directory"
    )
    parser.add_argument(
        "--site-dir",
        type=Path,
        default=None,
        help="Optional built MkDocs site/ directory to verify internal anchors and downloads",
    )
    args = parser.parse_args()

    example_count = validate_examples(args.docs_dir)
    validate_hyperparameter_exercise(args.docs_dir)
    validate_no_em_dashes(args.docs_dir)

    summary = f"OK: validated {example_count} JSON examples, local hyperparameter exercise, and em-dash rule"
    if args.site_dir is not None:
        page_count, download_count = validate_built_site(args.docs_dir, args.site_dir)
        summary += f"; verified {page_count} built HTML pages and {download_count} downloadable examples"

    print(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
