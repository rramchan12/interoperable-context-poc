import csv
from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
import shutil
import sys

import psutil
import pytest

from context_poc.evidence import inventory, run_process, sha256
from context_poc.config import build_matrix, load_config
from context_poc.runner import _check_real_run, execute_experiment, freeze_experiment


def test_evidence_inventory_excludes_disposable_profile_but_rejects_submission_links(tmp_path, monkeypatch):
    profile = tmp_path / "runtime-profile" / "temp"
    profile.mkdir(parents=True)
    temporary_link = profile / "pytest-current"
    temporary_link.write_text("disposable")
    final = tmp_path / "final"
    final.mkdir()
    submission = final / "validation.py"
    submission.write_text("submitted code")
    original = Path.is_symlink
    linked = {temporary_link}
    monkeypatch.setattr(Path, "is_symlink", lambda path: path in linked or original(path))
    with pytest.raises(ValueError, match="linked evidence"):
        inventory(tmp_path)
    assert inventory(tmp_path, exclude=("runtime-profile",)) == {"final/validation.py": sha256(submission)}
    linked.add(submission)
    with pytest.raises(ValueError, match="linked evidence"):
        inventory(tmp_path, exclude=("runtime-profile",))


@pytest.mark.parametrize(
    ("condition", "label", "stale_actions"),
    [("lean", "MH", 0), ("accumulated", "PH", 1)],
)
def test_mock_run_preserves_evidence_and_cannot_overwrite(config, tmp_path, condition, label, stale_actions):
    original_root = config.root
    shutil.copytree(original_root / "context-poc", tmp_path / "context-poc")
    shutil.copytree(original_root / "src", tmp_path / "src")
    shutil.copyfile(original_root / "pyproject.toml", tmp_path / "pyproject.toml")
    config = load_config(tmp_path / "context-poc" / "config" / "experiment.json")
    batch = execute_experiment(
        config, "smoke", agent="a", scenario="t2", condition=condition,
    )
    run_dir = next((batch / "raw").iterdir())
    record = json.loads((run_dir / "run.json").read_text())
    assert record["success"] is True and record["convention_compliant"] is True
    assert record["model_id"] == "mock-a" and record["agent_kind"] == "mock"
    assert record["total_tokens"] is None and record["cost_usd"] is None
    assert record["stale_action_count"] == stale_actions
    assert record["condition"] == condition
    assert record["outcome_status"] == "completed"
    scores = json.loads((run_dir / "scores.json").read_text())
    assert record["hidden_tests_passed"] == scores["functional"]["passed"]
    assert record["hidden_tests_total"] == scores["functional"]["total"]
    report = (tmp_path / "reports" / "smoke.md").read_text()
    assert "MACHINERY VALIDATION ONLY" in report
    assert f"| t2 | a | {label} |" in report
    assert "[manifest](../ledger/smoke/raw/" in report
    assert not (batch / "report.md").exists()
    manifest = json.loads((run_dir / "manifest.json").read_text())
    assert manifest["is_pilot"] is True
    assert manifest["context_loading"]["status"] == "configured_only"
    hashes = json.loads((run_dir / "hashes.json").read_text())
    assert all(sha256(run_dir / name) == digest for name, digest in hashes.items())
    assert "AGENTS.md" in (run_dir / "inputs" / "AGENTS.md").name
    assert "hidden_tests" not in {p.name for p in (run_dir / "final").rglob("*")}
    with (batch / "runs.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 1 and rows[0]["total_tokens"] == ""
    assert rows[0]["condition"] == condition
    with pytest.raises(FileExistsError):
        execute_experiment(config, "smoke", agent="a", scenario="t2", condition=condition)


def test_real_calls_are_blocked_before_creating_a_workspace(config, tmp_path):
    raw = deepcopy(config.raw)
    raw["runtime"]["version"] = None
    config = replace(config, raw=raw, results=tmp_path / "results")
    with pytest.raises(ValueError, match="allow-paid"):
        execute_experiment(config, "blocked", backend="copilot")
    with pytest.raises(ValueError, match="runtime version"):
        execute_experiment(config, "blocked", backend="copilot", allow_paid=True)
    assert not config.results.exists()


def test_scored_runs_cannot_be_cherry_picked(config, tmp_path):
    config = replace(config, results=tmp_path / "results")
    with pytest.raises(ValueError, match="filters"):
        execute_experiment(config, "filtered", pilot=False, agent="a")
    assert not config.results.exists()


def test_freeze_binds_schedule_and_rejects_changed_inputs(config, tmp_path, monkeypatch):
    raw = deepcopy(config.raw)
    raw["freeze"].update({"complete": True, "record_path": str(tmp_path / "freeze.json")})
    config = replace(config, raw=raw, results=tmp_path)
    monkeypatch.setattr("context_poc.runner.validate_preflight", lambda *args: {"verified": "test-only"})
    inputs = {"fixture": "original"}
    monkeypatch.setattr("context_poc.runner.experiment_inputs", lambda _: dict(inputs))
    path = freeze_experiment(config, "frozen")
    frozen = json.loads(path.read_text())
    assert frozen["schedule_sha256"] == sha256(path.with_suffix(".schedule.csv"))
    assert len(frozen["schedule"]) == 36
    _check_real_run(config, build_matrix(config, "frozen"), allow_paid=True)
    inputs["fixture"] = "changed"
    with pytest.raises(ValueError, match="frozen inputs changed"):
        _check_real_run(config, build_matrix(config, "frozen"), allow_paid=True)


def test_mid_batch_input_change_stops_and_records_incomplete_batch(config, tmp_path, monkeypatch):
    shutil.copytree(config.root / "context-poc", tmp_path / "context-poc")
    config = load_config(tmp_path / "context-poc" / "config" / "experiment.json")
    calls = []

    def changing_inputs(_):
        calls.append(True)
        return {"source": "initial" if len(calls) == 1 else "changed"}

    monkeypatch.setattr("context_poc.runner.experiment_inputs", changing_inputs)
    with pytest.raises(ValueError, match="inputs changed during"):
        execute_experiment(config, "changed", agent="a", scenario="t1", condition="lean")
    batch = config.results / "changed"
    assert json.loads((batch / "batch.json").read_text())["status"] == "incomplete"
    assert "Missing run records" in (config.root / "reports" / "changed.md").read_text()
    assert not (batch / "work").exists()


def test_timeout_stops_owned_descendants(tmp_path):
    pid_file = tmp_path / "child.pid"
    source = (
        "import pathlib, subprocess, sys, time; "
        "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)']); "
        f"pathlib.Path({str(pid_file)!r}).write_text(str(child.pid)); "
        "time.sleep(60)"
    )
    result = run_process(
        [sys.executable, "-c", source], tmp_path, tmp_path / "out.txt",
        tmp_path / "err.txt", timeout=1,
    )
    assert result.status == "timeout"
    assert pid_file.exists()
    assert not psutil.pid_exists(int(pid_file.read_text()))


def test_normal_completion_cleans_up_observed_background_children(tmp_path):
    pid_file = tmp_path / "child.pid"
    source = (
        "import pathlib, subprocess, sys, time; "
        "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)']); "
        f"pathlib.Path({str(pid_file)!r}).write_text(str(child.pid)); "
        "time.sleep(0.3)"
    )
    result = run_process(
        [sys.executable, "-c", source], tmp_path, tmp_path / "out.txt",
        tmp_path / "err.txt", timeout=5,
    )
    assert result.status == "completed"
    assert not psutil.pid_exists(int(pid_file.read_text()))
