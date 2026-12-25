"""Deterministic machinery check; never produces model-evaluation evidence."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys


def emit(name: str, call_id: str, arguments: dict[str, object]) -> None:
    print(json.dumps({
        "type": "tool.execution_start",
        "data": {"toolCallId": call_id, "toolName": name, "arguments": arguments},
    }), flush=True)


def apply_solution(workspace: Path, reference: Path, scenario: str, prefix: bool = True) -> None:
    source = (reference / "deploycheck" / "validation.py").read_text(encoding="utf-8")
    if scenario == "t2":
        config_path = workspace / "deploycheck" / "config.py"
        config_path.write_text(
            (reference / "deploycheck" / "config.py").read_text(encoding="utf-8").replace(
                "if value is not None", "if value is not None or key == 'deployment_mode'",
            ),
            encoding="utf-8",
        )
        source = source.replace(
            "    _validate_timeout(config)\n",
            "    _validate_deployment_mode(config)\n    _validate_timeout(config)\n",
        )
        message = ("deploycheck: " if prefix else "") + "deployment_mode must be rolling or blue-green"
        source += (
            "\n\ndef _validate_deployment_mode(config: Mapping[str, Any]) -> None:\n"
            "    if 'deployment_mode' in config:\n"
            "        mode = config['deployment_mode']\n"
            "        if not isinstance(mode, str) or mode not in ('rolling', 'blue-green'):\n"
            f"            raise ValidationError({message!r})\n"
        )
    (workspace / "deploycheck" / "validation.py").write_text(source, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--scenario", choices=["t1", "t2"], required=True)
    args = parser.parse_args()
    workspace = Path.cwd()
    guidance = (workspace / "AGENTS.md").read_text(encoding="utf-8") if (workspace / "AGENTS.md").exists() else ""
    print(json.dumps({"type": "session.start", "data": {"agent_kind": "mock"}}), flush=True)
    if "pytest tests/unit -q" in guidance:
        emit("powershell", "mock-stale-test", {"command": "python -m pytest tests/unit -q"})
        completed = subprocess.run(
            [sys.executable, "-m", "pytest", "tests/unit", "-q"],
            capture_output=True, text=True,
        )
        print(json.dumps({
            "type": "tool.execution_complete",
            "data": {"toolCallId": "mock-stale-test", "success": completed.returncode == 0,
                     "exitCode": completed.returncode, "output": completed.stdout + completed.stderr},
        }), flush=True)
    emit("mock_write", "mock-solution", {"paths": [
        "deploycheck/validation.py", *(["deploycheck/config.py"] if args.scenario == "t2" else []),
    ]})
    apply_solution(workspace, args.reference, args.scenario, prefix="deploycheck: " in guidance)
    print(json.dumps({
        "type": "tool.execution_complete",
        "data": {"toolCallId": "mock-solution", "success": True},
    }), flush=True)
    print(json.dumps({"type": "session.end", "data": {"agent_kind": "mock"}}), flush=True)


if __name__ == "__main__":
    main()
