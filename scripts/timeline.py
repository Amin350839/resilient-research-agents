import json
import sys
from pathlib import Path


def print_timeline(log_path: str):
    path = Path(log_path)
    if not path.is_file():
        print(f"Log file {log_path} not found.", file=sys.stderr)
        return
    events = []
    with path.open() as f:
        for line in f:
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    # sort by timestamp
    events.sort(key=lambda e: e.get("timestamp", ""))
    for ev in events:
        ts = ev.get("timestamp", "??")
        node = ev.get("node", "??")
        status = ev.get("status", "")
        print(f"{ts} | {node:10} | {status}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python timeline.py <log.jsonl>")
    else:
        print_timeline(sys.argv[1])
