"""Generate labeled HTTP access denials locally for a log detector."""

import json
from pathlib import Path


def main(run_dir: Path) -> None:
    context = json.loads((run_dir / "context.json").read_text(encoding="utf-8"))
    scenario = context["parameters"]["scenario"]
    output = run_dir / "output" / "artifacts" / "synthetic_denials.jsonl"
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as log:
        for second in range(scenario["denials_per_client"]):
            for client_label, client_ip in scenario["client_ips"].items():
                event = {
                    "synthetic": True,
                    "offset_seconds": second,
                    "client_label": client_label,
                    "client_ip": client_ip,
                    "server": context["node_id"],
                    "status": 403,
                }
                print(json.dumps(event), file=log)


if __name__ == "__main__":
    main(Path("/run/portfl"))
