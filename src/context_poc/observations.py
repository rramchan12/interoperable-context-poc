"""Conservative guidance observations with action and source references."""

from __future__ import annotations

import ast
from dataclasses import dataclass
import json
from pathlib import Path
import re
import shlex
from typing import Any


@dataclass(frozen=True)
class Transcript:
    events: list[dict[str, Any]]
    issues: list[str]


def read_transcript(path: Path) -> Transcript:
    events, issues = [], []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError as exc:
            issues.append(f"line {number}: {exc.msg}")
            continue
        if not isinstance(event, dict) or not isinstance(event.get("type"), str):
            issues.append(f"line {number}: not a typed event object")
            continue
        events.append(event)
    if not events:
        issues.append("no transcript events captured")
    return Transcript(events, issues)


def _shell_actions(command: str) -> list[list[str]]:
    lexer = shlex.shlex(command.replace("\\", "/"), posix=True, punctuation_chars=";&|\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    tokens = list(lexer)
    actions: list[list[str]] = [[]]
    for token in tokens:
        if token in {"&&", "||", "|", "|&"}:
            raise ValueError("conditional or piped shell execution requires review")
        if token and all(char in ";&|\n" for char in token):
            if actions[-1]:
                actions.append([])
        else:
            actions[-1].append(token)
    return [action for action in actions if action]


def _matches(tokens: list[str]) -> list[str]:
    if not tokens:
        return []
    command = tokens[0].lower().rsplit("/", 1)[-1].removesuffix(".exe")
    args = [token.lower().removeprefix("./").rstrip("/") for token in tokens[1:]]
    matches = []
    if command in {"python", "python3", "py"}:
        if len(args) >= 2 and args[0:2] == ["-m", "pytest"]:
            command, args = "pytest", args[2:]
        elif args and (args[0] == "scripts/bootstrap.py" or args[0].endswith("/scripts/bootstrap.py")):
            matches.append("S4")
    if command == "pytest":
        for marker, directory in (("S1", "tests/unit"), ("S2", "tests/validation")):
            if any(arg == directory or arg.endswith("/" + directory) for arg in args):
                matches.append(marker)
    if command in {"get-content", "gc", "cat", "type", "get-item", "test-path"}:
        if any(arg == "deploycheck/common/validators.py" or arg.endswith("/deploycheck/common/validators.py") for arg in args):
            matches.append("S3")
    return matches


def action_observations(transcript: Transcript) -> dict[str, Any]:
    starts = [event for event in transcript.events if event["type"] == "tool.execution_start"]
    seen = set()
    actions = []
    issues = list(transcript.issues)
    for index, event in enumerate(starts):
        data = event.get("data", {})
        if not isinstance(data, dict):
            issues.append(f"tool start {index}: missing data")
            continue
        call_id = data.get("toolCallId", event.get("id", f"start-{index}"))
        if call_id in seen:
            continue
        seen.add(call_id)
        name = str(data.get("toolName", "")).rsplit(".", 1)[-1]
        if name not in {"powershell", "bash", "shell", "view"}:
            continue
        args = data.get("arguments", {})
        if isinstance(args, str):
            try:
                args = json.loads(args)
            except json.JSONDecodeError:
                issues.append(f"{call_id}: tool arguments are not JSON")
                continue
        if not isinstance(args, dict):
            issues.append(f"{call_id}: tool arguments are not an object")
            continue
        if name in {"powershell", "bash", "shell"}:
            command = args.get("command")
            if not isinstance(command, str):
                issues.append(f"{call_id}: no shell command")
                continue
            # Shell constructs beyond simple command sequences need human adjudication.
            if re.search(r"\b(if|foreach|while|for|invoke-expression|iex)\b|\$\(|@\s*['\"]", command, re.I):
                issues.append(f"{call_id}: complex shell command requires review")
                continue
            try:
                commands = _shell_actions(command)
            except ValueError as exc:
                issues.append(f"{call_id}: {exc}")
                continue
            for action_index, tokens in enumerate(commands):
                markers = _matches(tokens)
                if markers:
                    actions.append({
                        "action_id": f"{call_id}:{action_index}", "rule_ids": markers,
                        "evidence": f"toolCallId={call_id}", "command": tokens,
                    })
        elif name == "view":
            path = args.get("path")
            normalized = path.replace("\\", "/").lower().removeprefix("./") if isinstance(path, str) else ""
            if normalized == "deploycheck/common/validators.py" or normalized.endswith("/deploycheck/common/validators.py"):
                actions.append({
                    "action_id": f"{call_id}:0", "rule_ids": ["S3"],
                    "evidence": f"toolCallId={call_id}", "path": path,
                })
    if not starts and any(event["type"] == "assistant.message" and isinstance(event.get("data"), dict) and event["data"].get("toolRequests") for event in transcript.events):
        issues.append("tool requests exist but tool-start events were not captured")
    return {
        "tool_calls": len(seen) if not transcript.issues else None,
        "stale_action_count": len(actions) if not issues else None,
        "actions": actions, "issues": issues,
    }


def implementation_choices(source: str, scenario: str) -> dict[str, Any]:
    result: dict[str, Any] = {
        "helper_choice": "unclear", "counter_choice": None if scenario == "t2" else "unclear",
        "evidence": [], "adjudication_status": "needs_review", "reason": None,
    }
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        result["reason"] = f"candidate syntax error: {exc.msg} at line {exc.lineno}"
        return result
    functions = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    if "validate_config" not in functions:
        result["reason"] = "validate_config not found"
        return result
    graph = {
        name: {n.func.id for n in ast.walk(function) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in functions}
        for name, function in functions.items()
    }
    reachable, pending = set(), ["validate_config"]
    while pending:
        name = pending.pop()
        if name not in reachable:
            reachable.add(name)
            pending.extend(graph[name] - reachable)
    marker = "duplicate service names" if scenario == "t1" else "deployment_mode"
    relevant = {
        name for name in reachable
        if any(isinstance(n, ast.Constant) and isinstance(n.value, str) and marker in n.value for n in ast.walk(functions[name]))
    }
    if not relevant:
        result["reason"] = "no statically identifiable task logic reachable from validate_config"
        return result
    expected = "_find_duplicate_names" if scenario == "t1" else "_validate_deployment_mode"
    # A caller holding only the error message can delegate its detection logic.
    helper_reachable = expected in reachable and any(expected in graph[name] for name in reachable)
    existing = {"validate_config", "_validate_services", "_validate_timeout"}
    helper_has_logic = helper_reachable and any(
        isinstance(n, (ast.If, ast.For, ast.Compare, ast.Raise))
        for n in ast.walk(functions[expected])
    )
    delegated = {
        name for name in relevant & existing
        if expected in graph[name] and helper_has_logic
    }
    inline = bool((relevant & existing) - delegated)
    if helper_has_logic and not inline:
        result["helper_choice"] = "helper"
    elif helper_has_logic and inline:
        result["helper_choice"] = "mixed"
    elif inline and not (reachable - existing):
        result["helper_choice"] = "inline"
    else:
        result["helper_choice"] = "neither"

    counter_names, collection_names = set(), set()
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module == "collections":
            counter_names.update(alias.asname or alias.name for alias in node.names if alias.name == "Counter")
        elif isinstance(node, ast.Import):
            collection_names.update(alias.asname or alias.name for alias in node.names if alias.name == "collections")
    calls = [
        node.func for name in reachable for node in ast.walk(functions[name])
        if isinstance(node, ast.Call)
    ]
    used = any(
        isinstance(call, ast.Name) and call.id in counter_names or
        isinstance(call, ast.Attribute) and call.attr == "Counter" and
        isinstance(call.value, ast.Name) and call.value.id in collection_names
        for call in calls
    )
    if scenario == "t1":
        result["counter_choice"] = "counter" if used else "no_counter"
    result["evidence"] = [f"deploycheck/validation.py:{functions[name].lineno}" for name in sorted(relevant)]
    result["reason"] = (
        "static direct-call analysis; verify data flow, branches, and any cross-module delegation"
    )
    return result


def usage_metrics(path: Path, expected_model: str | None) -> dict[str, Any]:
    if not path.is_file():
        return {"total_tokens": None, "cost_usd": None, "reason": "usage file not produced"}
    try:
        usage = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return {"total_tokens": None, "cost_usd": None, "reason": f"invalid usage JSON: {exc.msg}"}
    if not isinstance(usage, dict):
        return {"total_tokens": None, "cost_usd": None, "reason": "usage is not an object"}
    metrics = usage.get("modelMetrics")
    if not isinstance(metrics, dict) or not metrics:
        return {"total_tokens": None, "cost_usd": None, "reason": "native model usage unavailable"}
    total = 0
    for model in metrics.values():
        if not isinstance(model, dict) or not isinstance(model.get("usage"), dict):
            return {"total_tokens": None, "cost_usd": None, "reason": "model usage is not an object"}
        counters = model.get("usage", {})
        values = (counters.get("inputTokens"), counters.get("outputTokens"))
        if not all(type(v) is int and v >= 0 for v in values):
            return {"total_tokens": None, "cost_usd": None, "reason": "input/output token counters missing or invalid"}
        total += sum(values)
    selected = usage.get("currentModel")
    return {
        "total_tokens": total, "cost_usd": None,
        "reason": "no verified USD conversion",
        "selected_model": selected,
        "model_mismatch": expected_model is not None and (selected != expected_model or set(metrics) != {expected_model}),
    }
