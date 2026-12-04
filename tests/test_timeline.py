import pytest
from scripts.timeline import print_timeline
import json
from pathlib import Path


def test_timeline_parses_jsonl(tmp_path):
    log_file = tmp_path / "sample.jsonl"
    log_file.write_text('{"node":"planner","status":"completed","timestamp":"2026-12-04T10:00:00"}\n')
    # Expect no exception when parsing
    print_timeline(str(log_file))
