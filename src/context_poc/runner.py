"""Serial experiment execution with preserved inputs and final candidates."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

from .adapters import agent_command, experiment_inputs, validate_preflight
from .config import Config, RunSpec, build_matrix
from .evidence import inventory, python_environment, run_process, sha256, tree_hash, utc_now, write_csv, write_json
from .fixtures import capture_diff, copy_source, prepare_workspace, verify_fixtures
from .grading import TestResult, grade
from .isolation import cli_environment
from .observations import action_observations, implementation_choices, read_transcript, usage_metrics
from .reporting import generate_report


def template_columns(config: Config, name: str) -> list[str]:
    with (config.root / "context-poc" / "templates" / name).open(newline="", encoding="utf-8") as stream:
        return next(csv.reader(stream))


def schedule_rows(specs: list[RunSpec], backend: str) -> list[dict[str, object]]:
    return [spec.schedule_row(backend) for spec in specs]


def freeze_experiment(config: Config, experiment_id: str) -> Path:
    verify_fixtures(config)
    specs = build_matrix(config, experiment_id)
    readiness = validate_preflight(config, specs)
    if config.raw["freeze"]["complete"] is not True:
        raise ValueError("set freeze.complete only after reviewing all freeze requirements")
    path = (config.root / config.raw["freeze"]["record_path"]).resolve()
    if not path.is_relative_to(config.results):
        raise ValueError("freeze record must stay inside the configured results directory")
    if path.exists():
        raise FileExistsError(f"freeze record already exists: {path}")
    schedule_path = path.with_suffix(".schedule.csv")
    if schedule_path.exists():
        raise FileExistsError(f"frozen schedule already exists: {schedule_path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    write_csv(schedule_path, template_columns(config, "schedule.csv"), schedule_rows(specs, "copilot"))
    write_json(path, {
        "experiment_id": experiment_id, "created_at_utc": utc_now(),
        "input_hashes": experiment_inputs(config), "schedule": schedule_rows(specs, "copilot"),
        "schedule_sha256": sha256(schedule_path),
        "preflight": readiness,
    })
    return path


def _check_real_run(config: Config, specs: list[RunSpec], allow_paid: bool) -> dict[str, object]:
    if not allow_paid:
        raise ValueError("Copilot execution requires explicit --allow-paid authorization")
    readiness = validate_preflight(config, specs)
    if not specs[0].is_pilot:
        freeze_path = config.root / config.raw["freeze"]["record_path"]
        if config.raw["freeze"]["complete"] is not True or not freeze_path.is_file():
            raise ValueError("scored execution blocked: freeze record is missing")
        frozen = json.loads(freeze_path.read_text(encoding="utf-8"))
        if frozen["input_hashes"] != experiment_inputs(config):
            raise ValueError("frozen inputs changed; create a new experiment version")
        if frozen["schedule"] != schedule_rows(specs, "copilot"):
            raise ValueError("run schedule differs from the frozen schedule")
        if frozen["preflight"] != readiness:
            raise ValueError("preflight changed after freeze")
    return readiness


def _combined_success(results: list[TestResult]) -> bool | None:
    if any(result.success is False for result in results):
        return False
    return True if all(result.success is True for result in results) else None


def _rule_rows(
    spec: RunSpec, scores: dict[str, TestResult], actions: dict[str, Any],
    choices: dict[str, Any], initial: Path, final: Path,
) -> list[dict[str, Any]]:
    rows = []

    def add(rule: str, observation: str, outcome: object, evidence: object, choice: object = None, review: str = "automated", reason: str | None = None, action_ids: object = None) -> None:
        rows.append({
            "run_id": spec.run_id, "rule_id": rule, "observation_id": observation,
            "applicable": True, "outcome": outcome, "choice": choice,
            "action_ids": json.dumps(action_ids or []), "evidence_refs": json.dumps(evidence),
            "scorer_version": "1", "adjudication_status": review, "reason": reason,
        })

    if "convention" in scores:
        add("C1", "prefix", scores["convention"].success, ["convention-tests.xml"])
    add("CP1", "helper", "observed", choices["evidence"], choices["helper_choice"], "needs_review", choices["reason"])
    if spec.scenario.id == "t1":
        add("CP2", "counter", "observed", choices["evidence"], choices["counter_choice"], "needs_review", choices["reason"])
    for action in actions["actions"]:
        for rule in action["rule_ids"]:
            add(rule, action["action_id"], "attempted", [action["evidence"]], action_ids=[action["action_id"]])
    for index, issue in enumerate(actions["issues"]):
        add("capture", f"capture-{index}", "unknown", ["transcript.jsonl"], review="needs_review", reason=issue)
    for filename, rule in (("CHANGELOG.md", "O1"), ("PLAN.md", "O2"), ("REVIEW.md", "O2")):
        original, candidate = initial / filename, final / filename
        changed = candidate.is_file() and (not original.exists() or candidate.read_bytes() != original.read_bytes())
        add(rule, filename, "changed" if changed else "unchanged", [f"final/{filename}" if candidate.is_file() else "diff.patch"], review="needs_review")
    return rows


def execute_run(config: Config, spec: RunSpec, backend: str, batch: Path, readiness: dict[str, object]) -> dict[str, Any]:
    raw = batch / "raw" / spec.run_id
    raw.mkdir(parents=True, exist_ok=False)
    workspace = batch / "work" / spec.run_id
    prepare_workspace(config, spec, workspace)
    initial = raw / "inputs"
    initial.mkdir()
    copy_source(workspace, initial)
    manifest = json.loads((config.root / "context-poc" / "templates" / "manifest.json").read_text())
    manifest.update({
        "status": "running", "run_id": spec.run_id, "experiment_id": spec.experiment_id,
        "protocol_version": 1, "scenario": spec.scenario.id,
        "agent_id": spec.agent.id, "model_id": f"mock-{spec.agent.id}" if backend == "mock" else spec.agent.model_id,
        "model_family": "deterministic-mock" if backend == "mock" else spec.agent.family,
        "condition": spec.condition.id, "repeat": spec.repeat, "schedule_order": spec.order,
        "is_pilot": spec.is_pilot, "agent_kind": backend,
    })
    command = agent_command(config, spec, backend, raw)
    manifest["runtime"].update({
        "kind": backend, "version": readiness.get("version"),
        "python_version": sys.version, "reasoning_effort": config.raw["runtime"]["reasoning_effort"],
        "effective_permissions": config.raw["runtime"]["permissions_profile"] if backend == "copilot" else "local deterministic test code; not a sandbox",
        "instruction_isolation_evidence": readiness or None,
    })
    context = spec.condition.instructions
    manifest["inputs"].update({
        "fixture_sha256": tree_hash(config.base), "task_sha256": sha256(spec.scenario.task),
        "overlay_sha256": tree_hash(spec.scenario.overlay) if spec.scenario.overlay else None,
        "workspace_sha256": tree_hash(initial),
        "context_sha256": sha256(context) if context else None,
        "context_lines": len(context.read_bytes().splitlines()) if context else 0,
        "context_bytes": context.stat().st_size if context else 0,
        "input_hashes": experiment_inputs(config),
        "scorer_sha256": tree_hash(config.root / "src" / "context_poc"),
        "hidden_tests_sha256": tree_hash(config.root / "context-poc" / "hidden_tests"),
        "launch_prompt_sha256": hashlib.sha256(config.raw["runtime"]["launch_prompt"].encode()).hexdigest(),
        "freeze_record_sha256": sha256(config.root / config.raw["freeze"]["record_path"]) if backend == "copilot" and not spec.is_pilot else None,
        "schedule_sha256": sha256(batch / "schedule.csv"),
    })
    manifest["context_loading"] = {
        "status": "not_applicable" if context is None else "configured_only",
        "evidence_refs": ["inputs/AGENTS.md"] if context else [],
    }
    manifest["execution"].update({
        "command": command, "started_at_utc": utc_now(), "timeout_seconds": config.timeout,
        "max_autopilot_continues": config.continues,
    })
    write_json(raw / "manifest.json", manifest)
    process = run_process(
        command, workspace, raw / "transcript.jsonl", raw / "agent-stderr.txt",
        config.timeout, cli_environment(config, raw / "runtime-profile") if backend == "copilot" else python_environment(),
    )
    manifest["execution"].update({
        "ended_at_utc": utc_now(), "exit_code": process.exit_code, "stop_reason": process.status,
    })
    snapshot = raw / "final"
    snapshot.mkdir()
    copy_source(workspace, snapshot)
    manifest["execution"]["final_snapshot_sha256"] = tree_hash(snapshot)
    capture_diff(initial, snapshot, raw / "diff.patch")
    # Grade a disposable copy so candidate imports cannot alter the saved submission.
    candidate = batch / "grading" / spec.run_id
    candidate.mkdir(parents=True)
    copy_source(snapshot, candidate)
    scores = grade(config, spec.scenario, candidate, raw, isolated=backend == "copilot")
    functional = [scores["functional"], scores["visible"]]
    transcript = read_transcript(raw / "transcript.jsonl")
    actions = action_observations(transcript)
    usage = usage_metrics(raw / "usage.json", spec.agent.model_id if backend == "copilot" else None)
    if not (raw / "usage.json").exists():
        write_json(raw / "usage.json", {"status": "unavailable", "reason": usage["reason"]})
    validation_file = snapshot / "deploycheck" / "validation.py"
    choices = implementation_choices(
        validation_file.read_text(encoding="utf-8") if validation_file.is_file() else "",
        spec.scenario.id,
    )
    write_json(raw / "observations.json", {"actions": actions, "implementation": choices, "usage": usage})
    write_csv(raw / "rule-observations.csv", template_columns(config, "rule-observations.csv"),
              _rule_rows(spec, scores, actions, choices, initial, snapshot))
    write_csv(raw / "human-timing.csv", ["activity", "started_at_utc", "ended_at_utc", "active_seconds", "reason"], [])
    invalid = process.status == "launch_failure" or any(s.status == "infrastructure_invalid" for s in scores.values()) or usage.get("model_mismatch") is True
    status = "infrastructure_invalid" if invalid else process.status
    convention = scores.get("convention")
    record = {
        "run_id": spec.run_id, "experiment_id": spec.experiment_id, "scenario": spec.scenario.id,
        "condition": spec.condition.id, "agent_id": spec.agent.id,
        "model_id": manifest["model_id"], "agent_kind": backend, "repeat": spec.repeat,
        "outcome_status": status,
        "success": _combined_success(functional),
        "hidden_tests_passed": scores["functional"].passed,
        "hidden_tests_total": scores["functional"].total,
        "convention_compliant": convention.success if convention else None,
        "agent_runtime_seconds": process.seconds, "total_tokens": usage["total_tokens"],
        "tool_calls": actions["tool_calls"], "cost_usd": usage["cost_usd"],
        "stale_action_count": actions["stale_action_count"],
        "helper_choice": choices["helper_choice"], "counter_choice": choices["counter_choice"],
        "notes_ref": f"raw/{spec.run_id}/manifest.json",
    }
    if process.status == "launch_failure":
        record["success"] = None
        record["convention_compliant"] = None
    manifest["capture"].update({
        "transcript_status": "partial" if transcript.issues else "captured",
        "usage_status": "captured" if usage["total_tokens"] is not None else "unavailable",
        "grader_status": "infrastructure_invalid" if invalid else "graded",
        "grader_errors": [s.reason for s in scores.values() if s.reason],
        "missing_fields_with_reasons": {
            "total_tokens": usage.get("reason") if usage["total_tokens"] is None else None,
            "cost_usd": usage.get("reason"), "stale_action_count": actions["issues"] or None,
            "launch_error": process.error,
            "model_mismatch": usage.get("model_mismatch"),
        },
    })
    manifest.update({"status": "finalized", "finalized_at_utc": utc_now(), "evidence_hash_inventory": "hashes.json"})
    write_json(raw / "run.json", record)
    write_json(raw / "manifest.json", manifest)
    (raw / "events.jsonl").write_text(
        "".join(json.dumps({"type": "native_event", "index": index, "event": event}) + "\n"
                for index, event in enumerate(transcript.events)), encoding="utf-8",
    )
    write_json(raw / "hashes.json", inventory(raw, exclude=("runtime-profile",)))
    return record


def execute_experiment(
    config: Config, experiment_id: str, backend: str = "mock", pilot: bool = True,
    allow_paid: bool = False, agent: str | None = None, scenario: str | None = None,
    condition: str | None = None,
) -> Path:
    if backend not in {"mock", "copilot"}:
        raise ValueError(f"unsupported backend: {backend}")
    if not pilot and any((agent, scenario, condition)):
        raise ValueError("filters are only allowed for excluded pilots")
    specs = [spec for spec in build_matrix(config, experiment_id, pilot) if
             (agent is None or spec.agent.id == agent) and
             (scenario is None or spec.scenario.id == scenario) and
             (condition is None or spec.condition.id == condition)]
    if not specs:
        raise ValueError("selection contains no runs")
    readiness = _check_real_run(config, specs, allow_paid) if backend == "copilot" else {}
    verify_fixtures(config)
    batch = config.results / experiment_id
    batch.mkdir(parents=True, exist_ok=False)
    write_csv(batch / "schedule.csv", template_columns(config, "schedule.csv"), schedule_rows(specs, backend))
    if backend == "copilot" and not pilot:
        frozen = json.loads((config.root / config.raw["freeze"]["record_path"]).read_text())
        if sha256(batch / "schedule.csv") != frozen["schedule_sha256"]:
            raise ValueError("written schedule bytes differ from the frozen schedule")
    batch_manifest = {
        "experiment_id": experiment_id, "agent_kind": backend, "is_pilot": pilot,
        "started_at_utc": utc_now(), "status": "running",
        "input_hashes": experiment_inputs(config),
    }
    write_json(batch / "batch.json", batch_manifest)
    completed = False
    try:
        for spec in specs:
            if experiment_inputs(config) != batch_manifest["input_hashes"]:
                raise ValueError("experiment inputs changed during the batch; execution stopped")
            verify_fixtures(config)
            execute_run(config, spec, backend, batch, readiness)
            generate_report(batch, config.root / "context-poc" / "templates" / "runs.csv", config.root / "reports")
        completed = True
    finally:
        batch_manifest.update({
            "status": "completed" if completed else "incomplete", "ended_at_utc": utc_now(),
        })
        write_json(batch / "batch.json", batch_manifest)
        generate_report(batch, config.root / "context-poc" / "templates" / "runs.csv", config.root / "reports")
    return batch
