# Execution Status and Reproduction

**The scored experiment and retrospective workflow review are complete.**
The [aggregate analysis](real-experiment-20261225.md) is the current account:
36 attempts, 35 scored, 33 task passes, two task failures, and one unscored incident.
The [Clean PH follow-up](guidance-maintenance-plan.md) is planned, not started.

This short note replaces the completed step-by-step work log. It remains at
this path because the frozen real-agent guide links to it.

## Preserved Records

- [Version-2 freeze](../ledger/freeze-v2.json) and
  [36-row schedule](../ledger/freeze-v2.schedule.csv).
- [Scored ledger](../ledger/scored-20261225-v2/) and
  [retrospective annotations](../ledger/step7-workflow-analysis-20261225/).
- [Original batch exclusion](../ledger/scored-20261225/exclusion.json) and
  [version-2 continuation](../ledger/scored-20261225-v2/continuation.json).
- [Historical pilot/readiness summary](step-4-completion.md) and
  [preflight refresh](preflight-refresh-20261225.md).

Frozen source, configuration, guidance, and evidence are retained unchanged
by the publication refresh. The guides under `context-poc/` describe the
execution-time setup; their references to pending steps are historical.
Public freeze/preflight exports are not reusable launch attestations.

## Safe Local Validation

```powershell
python -m pytest
context-poc matrix --experiment-id preview
python docs\build_report.py
```

For a mock batch, use a new experiment ID. Do not regenerate reports against
the published ledger: that rewrites its CSV and breaks the evidence inventory.
See the [README](../README.md#5-running-the-poc).

## Before Another Paid Experiment

Provision the pinned runtime on the target host and repeat configuration-bound
isolation, dependency, model/reasoning, telemetry, and cleanup checks. Address
cleanup-failure capture and any continuation policy before execution.
Review guidance/outcome definitions, create a separate configuration and freeze,
and obtain explicit paid-run approval. Do not change or overwrite the completed
experiment to run the follow-up.
