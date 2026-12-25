"""Small result tables, kept separate for every execution batch."""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path
import statistics
from typing import Any

from .evidence import write_csv


CONDITION_LABELS = {
    "none": "None",
    "lean": "MH",
    "accumulated": "PH",
}


def generate_report(batch: Path, template: Path, reports: Path) -> list[dict[str, Any]]:
    schedule_path = batch / "schedule.csv"
    with schedule_path.open(newline="", encoding="utf-8") as stream:
        schedule = list(csv.DictReader(stream))
    records = []
    for scheduled in schedule:
        path = batch / "raw" / scheduled["run_id"] / "run.json"
        if path.is_file():
            records.append(json.loads(path.read_text(encoding="utf-8")))
    with template.open(newline="", encoding="utf-8") as stream:
        columns = next(csv.reader(stream))
    write_csv(batch / "runs.csv", columns, records)
    batch_manifest = json.loads((batch / "batch.json").read_text(encoding="utf-8"))
    mock = batch_manifest["agent_kind"] == "mock"
    lines = [
        "# Harness Guidance Evaluation Results", "",
        "**MACHINERY VALIDATION ONLY: deterministic mock agents, not model results.**"
        if mock else "**Excluded pilot runs.**" if batch_manifest["is_pilot"] else "**Scored experiment.**",
        "", f"Recorded {len(records)} of {len(schedule)} scheduled runs.", "",
        "Harness guidance labels: None (`none`), Minimal Harness (MH, `lean`), and Prescriptive Harness (PH, `accumulated`).",
        "Evidence IDs and instruction bytes are unchanged; these are adapted extensions of the earlier harness study.", "",
        "| Task | Model | Harness guidance | Task passes | Convention followed | Median time | Median tokens | Median tools | Median stale-rule detours |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    keys = sorted({(r["scenario"], r["agent_id"], r["condition"]) for r in schedule})
    for scenario, agent, condition in keys:
        group = [r for r in records if (r["scenario"], r["agent_id"], r["condition"]) == (scenario, agent, condition)]
        planned = sum((r["scenario"], r["agent_id"], r["condition"]) == (scenario, agent, condition) for r in schedule)

        def passes(field: str) -> str:
            available = [r[field] for r in group if r[field] is not None and r["outcome_status"] != "infrastructure_invalid"]
            return f"{sum(value is True for value in available)}/{len(available)} scored; {planned} planned"

        def median(field: str, unit: str = "") -> str:
            values = [r[field] for r in group if r[field] is not None and r["outcome_status"] != "infrastructure_invalid"]
            return f"{statistics.median(values):g}{unit} (n={len(values)})" if values else "unavailable (n=0)"

        convention = passes("convention_compliant") if scenario == "t2" else "not applicable"
        lines.append(
            f"| {scenario} | {agent} | {CONDITION_LABELS[condition]} | {passes('success')} | {convention} | "
            f"{median('agent_runtime_seconds', ' s')} | {median('total_tokens')} | "
            f"{median('tool_calls')} | {median('stale_action_count')} |"
        )
    lines += [
        "", "## Run Notes", "",
        "| Run | Status | Helper / Counter choice | Evidence |", "|---|---|---|---|",
    ]
    for record in records:
        report_path = reports / f"{batch.name}.md"
        notes = Path(os.path.relpath(batch / record["notes_ref"], report_path.parent)).as_posix()
        lines.append(
            f"| {record['run_id']} | {record['outcome_status']} | "
            f"{record['helper_choice']} / {record['counter_choice'] or 'not applicable'} | "
            f"[manifest]({notes}) |"
        )
    missing = [row["run_id"] for row in schedule if row["run_id"] not in {r["run_id"] for r in records}]
    if missing:
        lines += ["", "Missing run records: " + ", ".join(missing)]
    lines += [
        "", "Static implementation choices require review. Missing telemetry is not zero.",
        "See per-run manifests, scores, and rule observations before interpreting a summary.",
        "No statistical significance or equivalence is inferred from this small experiment.", "",
    ]
    reports.mkdir(parents=True, exist_ok=True)
    (reports / f"{batch.name}.md").write_text("\n".join(lines), encoding="utf-8")
    return records
