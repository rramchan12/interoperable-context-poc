"""Mock launch and fail-closed Copilot launch prerequisites."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

from .config import Config, RunSpec
from .evidence import inventory, sha256
from .isolation import SHELL_TOOLS, cli_environment, runtime_paths


PREFLIGHT_CHECKS = (
    "instruction_isolation", "workspace_isolation", "dependencies",
    "reasoning_support", "telemetry", "timeout_cleanup",
)


def experiment_inputs(config: Config) -> dict[str, str]:
    result = {}
    for folder in ("src/context_poc", "context-poc"):
        for name, digest in inventory(config.root / folder).items():
            result[f"{folder}/{name}"] = digest
    result["pyproject.toml"] = sha256(config.root / "pyproject.toml")
    return result


def validate_preflight(config: Config, specs: list[RunSpec]) -> dict[str, object]:
    runtime = config.raw["runtime"]
    if not runtime.get("version") or not runtime.get("permissions_profile"):
        raise ValueError("real execution blocked: runtime version and enforced permissions profile are not frozen")
    if not runtime.get("reasoning_support_verified_for_both"):
        raise ValueError("real execution blocked: common reasoning setting not verified")
    if not runtime.get("python_version") or not runtime.get("dependency_lock_sha256"):
        raise ValueError("real execution blocked: Python and dependency versions are not frozen")
    preflight_name = runtime.get("preflight_file")
    if not preflight_name:
        raise ValueError("real execution blocked: instruction/workspace isolation preflight is missing")
    path = (config.root / preflight_name).resolve()
    if not path.is_relative_to(config.root):
        raise ValueError("preflight must be stored under the project root")
    evidence = json.loads(path.read_text(encoding="utf-8"))
    if evidence.get("config_sha256") != sha256(config.path):
        raise ValueError("preflight does not match the current configuration bytes")
    if evidence.get("permissions_profile") != runtime["permissions_profile"]:
        raise ValueError("preflight permissions do not match the configuration")
    checks = evidence.get("checks", {})
    for name in PREFLIGHT_CHECKS:
        check = checks.get(name, {})
        if check.get("verified") is not True:
            raise ValueError(f"real execution blocked: {name} has not been verified")
        proof_name = check.get("evidence_file")
        if not isinstance(proof_name, str):
            raise ValueError(f"missing evidence file for {name}")
        proof = (path.parent / proof_name).resolve()
        if not proof.is_relative_to(path.parent) or not proof.is_file() or sha256(proof) != check.get("sha256"):
            raise ValueError(f"invalid preflight evidence for {name}")
    for spec in specs:
        if not spec.agent.model_id or spec.agent.model_id.lower() == "auto":
            raise ValueError(f"exact model ID required for {spec.agent.id}")
    if not specs[0].is_pilot:
        if any(not a.family or not a.model_id for a in config.agents) or len({a.family for a in config.agents}) != 2:
            raise ValueError("scored runs require two frozen models from different families")
    executable, _, _ = runtime_paths(config)
    if tuple(runtime["allowed_tools"]) != SHELL_TOOLS:
        raise ValueError("real execution requires the verified shell-only tool profile")
    profile = path.parent / "version-check"
    version = subprocess.run(
        [str(executable), "--version"], check=True, capture_output=True, text=True,
        env=cli_environment(config, profile), timeout=30,
    ).stdout.strip()
    if version != runtime["version"]:
        raise ValueError(f"CLI version changed: expected {runtime['version']!r}, found {version!r}")
    return {"preflight_sha256": sha256(path), "version": version, "executable": str(executable)}


def agent_command(config: Config, spec: RunSpec, backend: str, raw_dir: Path) -> list[str]:
    if backend == "mock":
        return [
            sys.executable, "-m", "context_poc.mock_agent", "--reference", str(config.base),
            "--scenario", spec.scenario.id,
        ]
    if backend != "copilot":
        raise ValueError(f"unsupported backend: {backend}")
    if not spec.agent.model_id:
        raise ValueError("Copilot requires a frozen model ID")
    executable, _, _ = runtime_paths(config)
    runtime = config.raw["runtime"]
    return [
        str(executable), "-p", runtime["launch_prompt"], "--model", spec.agent.model_id,
        "--reasoning-effort", runtime["reasoning_effort"],
        "--autopilot", "--max-autopilot-continues", str(config.continues),
        "--sandbox", "--disallow-temp-dir", "--disable-builtin-mcps",
        "--no-auto-update", "--no-ask-user", "--no-bash-env",
        "--trust-folder", "--sync-session=off",
        "--available-tools", *runtime["allowed_tools"],
        "--allow-tool", "shell",
        "--output-format", "json", "--usage-output-file", str(raw_dir / "usage.json"),
    ]
