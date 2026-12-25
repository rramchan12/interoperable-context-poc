from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from context_poc.adapters import PREFLIGHT_CHECKS, agent_command, validate_preflight
from context_poc.config import build_matrix
from context_poc.evidence import sha256


def test_copilot_command_keeps_root_context_and_has_no_unrestricted_permissions(config, tmp_path, monkeypatch):
    monkeypatch.setattr("context_poc.adapters.runtime_paths", lambda _: (Path("copilot-test"), tmp_path, tmp_path))
    spec = build_matrix(config, "preview")[0]
    spec = replace(spec, agent=replace(spec.agent, model_id="frozen-model"))
    command = agent_command(config, spec, "copilot", tmp_path)
    assert "--sandbox" in command
    assert "--disable-builtin-mcps" in command
    assert "--no-auto-update" in command
    assert not {"--allow-all", "--allow-all-tools", "--allow-all-paths", "--no-custom-instructions", "--resume", "--continue"} & set(command)
    assert command[command.index("--model") + 1] == "frozen-model"
    assert command[command.index("-p") + 1] == config.raw["runtime"]["launch_prompt"]


def test_preflight_binds_configuration_and_proof_files(config, tmp_path, monkeypatch):
    raw = deepcopy(config.raw)
    raw["runtime"].update({
        "version": "test-version", "permissions_profile": "verified-profile",
        "preflight_file": "preflight.json", "reasoning_support_verified_for_both": True,
        "python_version": "test-python", "dependency_lock_sha256": "test-lock",
    })
    path = tmp_path / "experiment.json"
    path.write_text(json.dumps(raw))
    agents = tuple(replace(a, model_id=f"model-{a.id}", family=f"family-{a.id}") for a in config.agents)
    config = replace(config, root=tmp_path, path=path, raw=raw, agents=agents)
    proof = tmp_path / "proof.txt"
    proof.write_text("test-only preflight evidence")
    preflight = {
        "config_sha256": sha256(path), "permissions_profile": "verified-profile",
        "checks": {name: {
            "verified": True, "evidence_file": "proof.txt", "sha256": sha256(proof),
        } for name in PREFLIGHT_CHECKS},
    }
    (tmp_path / "preflight.json").write_text(json.dumps(preflight))
    monkeypatch.setattr("context_poc.adapters.runtime_paths", lambda _: (Path("copilot-test"), tmp_path, tmp_path))
    monkeypatch.setattr("context_poc.adapters.cli_environment", lambda *args: {})
    monkeypatch.setattr("context_poc.adapters.subprocess.run", lambda *args, **kwargs: SimpleNamespace(stdout="test-version\n"))
    specs = build_matrix(config, "test")
    assert validate_preflight(config, specs)["version"] == "test-version"
    proof.write_text("modified evidence")
    with pytest.raises(ValueError, match="invalid preflight evidence"):
        validate_preflight(config, specs)


def test_clean_environment_drops_host_injection_and_python_overrides(tmp_path, monkeypatch):
    from context_poc.isolation import clean_environment

    for key in ("COPILOT_AGENT_SESSION_ID", "COPILOT_CLI_RUN_AS_NODE", "PYTHONPATH", "PYTEST_ADDOPTS", "GITHUB_TOKEN"):
        monkeypatch.setenv(key, "must-not-inherit")
    env = clean_environment(tmp_path)
    assert not any(env.get(key) for key in (
        "COPILOT_AGENT_SESSION_ID", "COPILOT_CLI_RUN_AS_NODE", "PYTHONPATH", "PYTEST_ADDOPTS", "GITHUB_TOKEN",
    ))
    assert Path(env["COPILOT_HOME"]).is_relative_to(tmp_path)
    assert Path(env["TEMP"]).is_relative_to(tmp_path)


def test_grading_policy_contains_candidate_execution(config, tmp_path, monkeypatch):
    from context_poc.isolation import grading_command

    sandbox = tmp_path / "executor.exe"
    monkeypatch.setattr("context_poc.isolation.runtime_paths", lambda _: (sandbox, tmp_path, sandbox))
    candidate, hidden, output = (tmp_path / name for name in ("candidate", "hidden", "output"))
    output.mkdir()
    policy = output / "policy.json"
    command, env = grading_command(config, ["python", "-m", "pytest"], output, policy, [candidate, hidden], 5)
    request = json.loads(policy.read_text())
    assert command == [str(sandbox), str(policy)]
    assert request["process"]["inheritDefaultEnv"] is False
    assert request["process"]["timeout"] == 5000
    assert request["filesystem"]["readwritePaths"] == [str(output), env["TEMP"]]
    assert str(candidate) in request["filesystem"]["readonlyPaths"]
    assert request["network"]["egress"]["default"] == "deny"
    assert request["network"]["ingress"]["hostLoopback"] == "deny"
    assert request["processContainer"]["capabilities"] == []
