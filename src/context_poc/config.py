"""Typed experiment configuration and seeded run ordering."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import random
import re
from typing import Any


def positive_int(value: object, name: str) -> int:
    if type(value) is not int or value < 1:
        raise ValueError(f"{name} must be a positive integer")
    return value


def identifier(value: str) -> str:
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,100}", value):
        raise ValueError(f"invalid identifier: {value!r}")
    return value


@dataclass(frozen=True)
class Agent:
    id: str
    candidate: str | None
    model_id: str | None
    family: str | None


@dataclass(frozen=True)
class Condition:
    id: str
    instructions: Path | None


@dataclass(frozen=True)
class Scenario:
    id: str
    task: Path
    overlay: Path | None
    hidden: Path


@dataclass(frozen=True)
class Config:
    root: Path
    path: Path
    raw: dict[str, Any]
    scenarios_path: Path
    base: Path
    scenarios: tuple[Scenario, ...]
    agents: tuple[Agent, ...]
    conditions: tuple[Condition, ...]
    repeats: int
    seed: int
    timeout: int
    continues: int
    results: Path


def load_config(path: Path) -> Config:
    path = path.resolve()
    root = path.parents[2]
    raw = json.loads(path.read_text(encoding="utf-8"))

    def local(value: str) -> Path:
        candidate = (root / value).resolve()
        if not candidate.is_relative_to(root):
            raise ValueError(f"input path must stay under project root: {value}")
        return candidate

    scenarios_path = local(raw["experiment"]["scenarios_file"])
    scenarios = json.loads(scenarios_path.read_text(encoding="utf-8"))
    if raw["reference"]["revision"] != scenarios["source_revision"]:
        raise ValueError("fixture and experiment source revisions differ")
    agents = tuple(Agent(
        identifier(a["id"]), a["model_candidate"], a["frozen_model_id"], a["model_family"],
    ) for a in raw["agents"])
    conditions = tuple(Condition(
        identifier(c["id"]), local(c["instructions"]) if c["instructions"] else None,
    ) for c in raw["conditions"])
    tasks = tuple(Scenario(
        identifier(s["id"]), local(s["task"]),
        local(s["overlay"]) if s["overlay"] else None, local(s["planned_hidden_suite"]),
    ) for s in scenarios["scenarios"])
    if [a.id for a in agents] != ["a", "b"]:
        raise ValueError("expected agent order a, b")
    if [c.id for c in conditions] != ["none", "lean", "accumulated"]:
        raise ValueError("expected harness-guidance ID order none, lean, accumulated")
    if [s.id for s in tasks] != ["t1", "t2"]:
        raise ValueError("expected task order t1, t2")
    if conditions[0].instructions is not None:
        raise ValueError("None must not have an instruction file")
    lean_path, accumulated_path = conditions[1].instructions, conditions[2].instructions
    if lean_path is None or accumulated_path is None:
        raise ValueError("Minimal Harness (MH) and Prescriptive Harness (PH) require instruction files")
    lean, accumulated = lean_path.read_bytes(), accumulated_path.read_bytes()
    if not accumulated.startswith(lean) or not 10 <= len(lean.splitlines()) <= 15:
        raise ValueError("PH must begin with the exact 10-15-line MH payload")
    repeats = positive_int(raw["experiment"]["repeats"], "repeats")
    if len(agents) * len(conditions) * len(tasks) * repeats != raw["experiment"]["scored_runs"]:
        raise ValueError("scored_runs does not match the matrix")
    if type(raw["experiment"]["seed"]) is not int:
        raise ValueError("seed must be an integer")
    return Config(
        root, path, raw, scenarios_path, local(scenarios["fixture_base"]),
        tasks, agents, conditions, repeats, raw["experiment"]["seed"],
        positive_int(raw["runtime"]["timeout_seconds"], "timeout_seconds"),
        positive_int(raw["runtime"]["max_autopilot_continues"], "max_autopilot_continues"),
        local(raw["experiment"]["results_dir"]),
    )


@dataclass(frozen=True)
class RunSpec:
    experiment_id: str
    run_id: str
    scenario: Scenario
    agent: Agent
    condition: Condition
    repeat: int
    order: int
    is_pilot: bool

    def schedule_row(self, backend: str) -> dict[str, object]:
        return {
            "experiment_id": self.experiment_id, "run_id": self.run_id,
            "scenario": self.scenario.id, "agent_id": self.agent.id,
            "model_id": f"mock-{self.agent.id}" if backend == "mock" else self.agent.model_id,
            "condition": self.condition.id, "repeat": self.repeat,
            "block_id": f"r{self.repeat}-{self.scenario.id}",
            "schedule_order": self.order, "is_pilot": self.is_pilot,
            "replacement_for": None,
        }


def build_matrix(config: Config, experiment_id: str, pilot: bool = False) -> list[RunSpec]:
    identifier(experiment_id)
    rng = random.Random(config.seed)
    result = []
    for repeat in range(1, (1 if pilot else config.repeats) + 1):
        for scenario in config.scenarios:
            combinations = [(a, c) for a in config.agents for c in config.conditions]
            rng.shuffle(combinations)
            for agent, condition in combinations:
                run_id = f"{experiment_id}-{scenario.id}-{agent.id}-{condition.id}-r{repeat}"
                result.append(RunSpec(
                    experiment_id, run_id, scenario, agent, condition,
                    repeat, len(result) + 1, pilot,
                ))
    return result
