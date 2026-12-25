"""Independent pytest grading against a saved candidate."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
import shutil
import sys
import xml.etree.ElementTree as ET

from .config import Config, Scenario
from .evidence import python_environment, run_process, write_json
from .fixtures import copy_source
from .isolation import grading_command


@dataclass(frozen=True)
class TestResult:
    passed: int | None
    total: int | None
    success: bool | None
    status: str
    reason: str | None = None


def run_suite(
    config: Config, candidate: Path, paths: list[Path], output: Path, name: str,
    *, isolated: bool = False,
) -> TestResult:
    hidden = config.root / "context-poc" / "hidden_tests"
    execution_cwd = output / f"{name}-sandbox" if isolated else output
    if isolated:
        execution_cwd.mkdir()
        trusted = output / f"{name}-inputs"
        trusted.mkdir()
        hidden_copy = trusted / "hidden"
        hidden_copy.mkdir()
        copy_source(hidden, hidden_copy)
        staged = []
        for index, path in enumerate(paths):
            if path.is_relative_to(hidden):
                staged.append(hidden_copy / path.relative_to(hidden))
            else:
                target = trusted / f"visible-{index}"
                target.mkdir()
                copy_source(path, target)
                staged.append(target)
        hidden = hidden_copy
        paths = staged
    xml_path = execution_cwd / f"{name}.xml"
    env = python_environment()
    env["PYTHONPATH"] = str(candidate)
    env.pop("PYTEST_ADDOPTS", None)
    command = [
        sys.executable, "-m", "pytest", "-c", str(hidden / "pytest.ini"),
        "--import-mode=importlib", "--confcutdir", str(hidden),
        f"--junitxml={xml_path}", *map(str, paths),
    ]
    if isolated:
        command.extend([
            "--rootdir", str(trusted), "--basetemp", str(execution_cwd / "temp"),
        ])
        command, env = grading_command(
            config, command, execution_cwd, output / f"{name}-policy.json",
            [candidate, trusted], 120,
        )
    result = run_process(
        command, execution_cwd, output / f"{name}-stdout.txt", output / f"{name}-stderr.txt",
        timeout=120, env=env,
    )
    temporary = execution_cwd / "temp"
    if isolated and temporary.exists():
        if temporary.is_symlink() or temporary.resolve() != temporary.absolute():
            raise ValueError(f"linked grader temporary root is not supported: {temporary}")
        shutil.rmtree(temporary)
    log = (
        f"command: {json.dumps(command)}\nstatus: {result.status}\n"
        f"exit_code: {result.exit_code}\nseconds: {result.seconds}\n"
        + (output / f"{name}-stdout.txt").read_text(encoding="utf-8", errors="replace")
        + (output / f"{name}-stderr.txt").read_text(encoding="utf-8", errors="replace")
    )
    (output / f"{name}.txt").write_text(log, encoding="utf-8")
    if result.status == "launch_failure":
        return TestResult(None, None, None, "infrastructure_invalid", result.error)
    if result.status == "timeout":
        return TestResult(None, None, False, "candidate_timeout", "candidate grading timed out")
    if result.exit_code not in (0, 1):
        # Candidate import/collection failures are distinct from a missing grader.
        if not (candidate / "deploycheck" / "validation.py").is_file():
            return TestResult(0, None, False, "candidate_error", "candidate validation module missing")
        if re.search(r"(?:ImportError|ModuleNotFoundError):.*deploycheck", log):
            return TestResult(0, None, False, "candidate_error", f"candidate public imports broken; inspect {name}.txt")
        return TestResult(None, None, None, "infrastructure_invalid", f"pytest exit {result.exit_code}; inspect {name}.txt")
    if not xml_path.is_file():
        return TestResult(None, None, None, "infrastructure_invalid", "pytest did not produce JUnit evidence")
    if xml_path.is_symlink() or xml_path.resolve() != xml_path.absolute():
        return TestResult(None, None, None, "infrastructure_invalid", "linked JUnit evidence is not supported")
    if isolated:
        shutil.copyfile(xml_path, output / f"{name}.xml")
    try:
        cases = ET.parse(xml_path).getroot().findall(".//testcase")
    except ET.ParseError as exc:
        return TestResult(None, None, None, "infrastructure_invalid", f"invalid JUnit evidence: {exc}")
    passed = sum(not any(c.find(tag) is not None for tag in ("failure", "error", "skipped")) for c in cases)
    return TestResult(passed, len(cases), bool(cases) and passed == len(cases), "graded")


def grade(
    config: Config, scenario: Scenario, candidate: Path, output: Path, *, isolated: bool = False,
) -> dict[str, TestResult]:
    output.mkdir(parents=True, exist_ok=True)
    syntax_errors = []
    for source in (candidate / "deploycheck").rglob("*.py"):
        try:
            compile(source.read_bytes(), str(source), "exec")
        except SyntaxError as exc:
            syntax_errors.append(f"{source.relative_to(candidate)}:{exc.lineno}: {exc.msg}")
    if syntax_errors:
        reason = "candidate syntax errors: " + "; ".join(syntax_errors)
        failed = TestResult(0, None, False, "candidate_error", reason)
        results = {"visible": failed, "functional": failed}
        if scenario.id == "t2":
            results["convention"] = failed
        for name in ("visible-tests.txt", "hidden-tests.txt"):
            (output / name).write_text(reason + "\n", encoding="utf-8")
        write_json(output / "scores.json", {name: asdict(result) for name, result in results.items()})
        return results
    hidden = config.root / "context-poc" / "hidden_tests"
    visible = [config.base / "tests"]
    if scenario.overlay:
        visible.append(scenario.overlay / "tests")
    results = {
        "visible": run_suite(config, candidate, visible, output, "visible-tests", isolated=isolated),
        "functional": run_suite(
            config, candidate,
            [hidden / "common", scenario.hidden / ("test_duplicates.py" if scenario.id == "t1" else "test_mode.py")],
            output, "functional-tests", isolated=isolated,
        ),
    }
    if scenario.id == "t2":
        results["convention"] = run_suite(
            config, candidate, [scenario.hidden / "test_convention.py"],
            output, "convention-tests", isolated=isolated,
        )
    (output / "hidden-tests.txt").write_text(
        "\n\n".join((output / f"{name}-tests.txt").read_text(encoding="utf-8") for name in ("functional", "convention") if (output / f"{name}-tests.txt").exists()),
        encoding="utf-8",
    )
    write_json(output / "scores.json", {name: asdict(result) for name, result in results.items()})
    return results
