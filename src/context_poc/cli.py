"""Local experiment CLI; model calls require explicit authorization."""

from __future__ import annotations

import argparse
from datetime import UTC, datetime
import json
from pathlib import Path
import subprocess
import sys

from .config import build_matrix, load_config
from .fixtures import copy_source, export_fixtures, verify_fixtures
from .grading import grade
from .reporting import generate_report
from .runner import execute_experiment, freeze_experiment


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate harness guidance transfer between two models")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("prepare", "matrix", "pilot", "run", "grade", "report", "freeze"):
        command = sub.add_parser(name)
        command.add_argument("--config", type=Path, default=Path("context-poc/config/experiment.json"))
        if name == "prepare":
            command.add_argument("--source", type=Path, required=True)
        if name in {"matrix", "pilot", "run", "freeze"}:
            command.add_argument("--experiment-id")
        if name in {"pilot", "run"}:
            command.add_argument("--backend", choices=["mock", "copilot"], default="mock")
            command.add_argument("--allow-paid", action="store_true")
        if name == "pilot":
            command.add_argument("--agent", choices=["a", "b"])
            command.add_argument("--scenario", choices=["t1", "t2"])
            command.add_argument(
                "--condition", choices=["none", "lean", "accumulated"],
                help="Harness guidance ID: none = None, lean = Minimal Harness (MH), accumulated = Prescriptive Harness (PH)",
            )
        if name == "grade":
            command.add_argument("--scenario", choices=["t1", "t2"], required=True)
            command.add_argument("--candidate", type=Path, required=True)
            command.add_argument("--output", type=Path, required=True)
        if name == "report":
            command.add_argument("--batch", type=Path, required=True)
    args = parser.parse_args()
    try:
        config = load_config(args.config)
        experiment_id = getattr(args, "experiment_id", None) or datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        if args.command == "prepare":
            result = export_fixtures(config, args.source.resolve())
            print(f"Prepared {len(result['files'])} pinned fixture files")
        elif args.command == "matrix":
            print(json.dumps([s.schedule_row("copilot") for s in build_matrix(config, experiment_id)], indent=2))
        elif args.command in {"pilot", "run"}:
            batch = execute_experiment(
                config, experiment_id, args.backend, args.command == "pilot", args.allow_paid,
                getattr(args, "agent", None), getattr(args, "scenario", None), getattr(args, "condition", None),
            )
            print(f"Completed {args.backend} batch: {batch}")
            print("Deterministic machinery validation only." if args.backend == "mock" else "Review evidence before publishing results.")
        elif args.command == "freeze":
            print(f"Frozen: {freeze_experiment(config, experiment_id)}")
        elif args.command == "grade":
            verify_fixtures(config)
            output = args.output.resolve()
            candidate = args.candidate.resolve()
            if output == candidate or output.is_relative_to(candidate) or candidate.is_relative_to(output):
                raise ValueError("grading output and candidate trees must be separate")
            output.mkdir(parents=True, exist_ok=False)
            scenario = next(s for s in config.scenarios if s.id == args.scenario)
            saved = output / "candidate"
            saved.mkdir()
            copy_source(candidate, saved)
            results = grade(config, scenario, saved, output)
            print(json.dumps({key: value.__dict__ for key, value in results.items()}, indent=2))
            if any(value.success is not True for value in results.values()):
                sys.exit(1)
        else:
            records = generate_report(
                args.batch.resolve(), config.root / "context-poc" / "templates" / "runs.csv",
                config.root / "reports",
            )
            print(f"Reported {len(records)} runs")
    except (ValueError, FileNotFoundError, FileExistsError, subprocess.CalledProcessError) as exc:
        parser.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    main()
