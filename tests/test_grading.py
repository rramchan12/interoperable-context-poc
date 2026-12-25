from pathlib import Path

import pytest

from context_poc.evidence import ProcessResult, inventory
from context_poc.grading import grade, run_suite
from context_poc.mock_agent import apply_solution


@pytest.mark.parametrize(
    ("scenario_id", "candidate_kind", "expected_success", "expected_convention"),
    [
        ("t1", "untreated", False, None),
        ("t1", "correct", True, None),
        ("t1", "wrong-order", False, None),
        ("t2", "untreated", False, False),
        ("t2", "unprefixed", True, False),
        ("t2", "correct", True, True),
        ("t2", "lost-cli-null", False, True),
        ("t2", "changed-old-errors", False, True),
    ],
)
def test_grading_counterexamples(
    config, candidate_factory, tmp_path, scenario_id, candidate_kind,
    expected_success, expected_convention,
):
    scenario, candidate = candidate_factory(scenario_id)
    target = candidate / "deploycheck" / "validation.py"
    if candidate_kind != "untreated":
        apply_solution(candidate, config.base, scenario_id, prefix=candidate_kind != "unprefixed")
    if candidate_kind == "wrong-order":
        text = target.read_text().replace(
            "f\"duplicate service names: {', '.join(duplicates)}\"",
            "f\"duplicate service names: {', '.join(dict.fromkeys(service['name'] for service in services if service['name'] in duplicates))}\"",
        )
        target.write_text(text)
    if candidate_kind == "changed-old-errors":
        target.write_text(target.read_text().replace(
            'ValidationError("timeout_seconds', 'ValidationError("deploycheck: timeout_seconds',
        ))
    if candidate_kind == "lost-cli-null":
        config_file = candidate / "deploycheck" / "config.py"
        config_file.write_bytes((config.base / "deploycheck" / "config.py").read_bytes())
    results = grade(config, scenario, candidate, tmp_path / "scores")
    assert results["functional"].success is expected_success
    assert results["functional"].total > 0
    assert results["visible"].status == "graded"
    if expected_convention is None:
        assert "convention" not in results
    else:
        assert results["convention"].success is expected_convention


def test_deleted_or_weakened_agent_tests_do_not_change_grader(config, candidate_factory, tmp_path):
    scenario, candidate = candidate_factory("t1")
    for path in (candidate / "tests").glob("*.py"):
        path.write_text("def test_always_passes():\n    pass\n")
    results = grade(config, scenario, candidate, tmp_path / "scores")
    assert results["visible"].success is False
    assert results["functional"].success is False


def test_candidate_syntax_error_is_failure_not_infrastructure(config, candidate_factory, tmp_path):
    scenario, candidate = candidate_factory("t2")
    (candidate / "deploycheck" / "validation.py").write_text("not valid python syntax !")
    results = grade(config, scenario, candidate, tmp_path / "scores")
    assert all(result.success is False and result.status == "candidate_error" for result in results.values())


def test_contained_grading_cleans_only_private_pytest_temp(config, candidate_factory, tmp_path, monkeypatch):
    _, candidate = candidate_factory("t1")
    output = tmp_path / "output"
    output.mkdir()
    sentinel = output / "keep.txt"
    sentinel.write_text("retained evidence")
    monkeypatch.setattr("context_poc.grading.grading_command", lambda config, command, *args: (command, {}))

    def completed_pytest(command, cwd, stdout, stderr, **kwargs):
        temporary = cwd / "temp"
        temporary.mkdir()
        (temporary / "ephemeral.txt").write_text("pytest temporary content")
        xml = Path(next(arg.split("=", 1)[1] for arg in command if arg.startswith("--junitxml=")))
        xml.write_text('<testsuites><testsuite><testcase name="example"/></testsuite></testsuites>')
        stdout.write_text("")
        stderr.write_text("")
        return ProcessResult(0, 0, "completed")

    monkeypatch.setattr("context_poc.grading.run_process", completed_pytest)
    run_suite(config, candidate, [config.base / "tests"], output, "suite", isolated=True)
    assert not (output / "suite-sandbox" / "temp").exists()
    assert sentinel.read_text() == "retained evidence"
    assert (candidate / "deploycheck" / "validation.py").is_file()
    assert "suite.xml" in inventory(output)
