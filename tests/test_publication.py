import csv
from pathlib import Path
from statistics import median

import pytest

from docs import build_report


def reviewed_rows():
    root = Path(__file__).resolve().parents[1]
    with (root / "ledger/scored-20261225-v2/runs.csv").open(newline="", encoding="utf-8") as stream:
        attempts = list(csv.DictReader(stream))
    with (root / "ledger/step7-workflow-analysis-20261225/workflow.csv").open(newline="", encoding="utf-8") as stream:
        workflow = list(csv.DictReader(stream))
    return attempts, workflow


def test_publication_retains_invalid_attempt_without_including_its_effort(monkeypatch):
    attempts, workflow = reviewed_rows()
    invalid = next(row for row in attempts if row["outcome_status"] == "infrastructure_invalid")
    invalid["agent_runtime_seconds"] = "999999999"
    invalid["total_tokens"] = "999999999"
    monkeypatch.setattr(build_report, "read_csv", lambda path: attempts if path.name == "runs.csv" else workflow)
    report = build_report.build_report()
    successful_capture = [
        row for row in attempts
        if (row["scenario"], row["agent_id"], row["condition"]) == ("t1", "b", "accumulated")
        and row["outcome_status"] != "infrastructure_invalid"
    ]
    tokens = median(float(row["total_tokens"]) for row in successful_capture)
    assert f"<td>{tokens:,.0f}</td>" in report
    assert '<td class="unscored">Not scored</td>' in report
    assert "<td>999,999,999</td>" in report
    assert "<strong>999999999 s</strong>" not in report


def test_publication_rejects_missing_workflow_annotation(monkeypatch):
    attempts, workflow = reviewed_rows()
    monkeypatch.setattr(build_report, "read_csv", lambda path: attempts if path.name == "runs.csv" else workflow[:-1])
    with pytest.raises(ValueError, match="match every scored run"):
        build_report.build_report()
