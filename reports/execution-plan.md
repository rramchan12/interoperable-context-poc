# PoC Execution Plan

## Current State

Steps 1-4 are complete. No scored model runs have started, the matrix remains
36 runs, and `freeze.complete` is false. MH is unchanged after source-only
pilots. Model A is `gpt-5.6-sol`; B is `claude-sonnet-5.6`.

This extends the earlier Minimal Harness (MH)/Prescriptive Harness (PH) study to two models.
Display names are None, MH, and PH; evidence IDs remain `none`, `lean`, and
`accumulated`. Current guidance lives under `context-poc/harness/mh/` and
`context-poc/harness/ph/`. The 2026-12-25 naming/framing and folder update
preserves guidance bytes, fixtures, graders, and historical evidence. It changes
configuration/input-path hashes; the [preflight refresh](preflight-refresh-20261225.md)
now verifies the current layout.

Historical preflight remains evidence of step 4. The
[current record](../ledger/preflight-refresh-20261225/preflight.json) passed all
six checks with 10 excluded neutral model sessions. Freeze remains incomplete
and scored-run approval has not been granted.

| Step | Work | Status | Evidence |
|---|---|---|---|
| 1 | Pinned fixtures, task prompts, provenance | Complete | 10 source files from revision `2b513438bab582889a06fff516cf72e026b9e17c` |
| 2 | Independent functional/regression/convention grading | Complete | Correct and incorrect candidate counterexamples |
| 3 | Runner, capture, schedule, reporting | Complete | [36-combination mock validation](../ledger/validation/steps-1-3-validation-20261224/) |
| 4 | Isolation preflight, excluded A pilots, B selection | Complete | [Completion report](step-4-completion.md) and [preflight ledger](../ledger/preflight/) |
| 5 | Freeze and execute 36 scored runs | Pending; preflight refresh complete | Requires freeze review and separate scored-run approval |
| 6 | Curate measured findings and article | Pending | [Result template](experiment-template.md) remains empty |

## Step 4 Decisions

- Native CLI 1.0.124; clean per-run profile; common `high` reasoning.
- Shell-only tool profile and independently contained candidate grading.
- Six preflight checks passed; actual timeout/background cleanup tested.
- B selected through neutral checks, never T1/T2 performance.
- [T1 A-only MH pilot](../ledger/pilots/step4-a-t1-lean-02/): 30/30 hidden
  functional checks and 6/6 original regressions.
- [T2 A-only MH pilot](../ledger/pilots/step4-a-t2-lean-01/): 49/49 hidden
  functional checks, 5/5 regressions, and 11/11 prefix checks.
- [First T1 capture incident](../ledger/pilots/step4-a-t1-lean-01/exclusion.json)
  preserved separately; never substituted silently.
- MH retained at 13 lines; PH retains its exact prefix and 203 lines.
- [Contradictions documented](harness-quality-review.md); no additional condition
  or altered treatment has been approved.

## Artifact Layout

- `ledger/`: execution tables, reviewed captures, tests, snapshots, hash
  inventories, neutral checks, and exclusions.
- `reports/`: all generated batch reports, execution plan, interpretation,
  quality review, and article bridge.
- `ledger/.private/`: ignored, untouched originals and superseded development
  captures; not public evidence or reusable launch approval.
- `.runtime-tools/`: ignored local executor binaries, not execution artifacts.

Public exports omit system/instruction events, reasoning fields, credentials,
runtime profiles, and caches. Export inventories hash exported bytes and retain
the original record/inventory digest where available.

## Validation and Next Steps

All 34 machinery tests passed after the preflight refresh, including report display
labels, unchanged evidence IDs, ledger paths, and reports-only Markdown output.
Integrity checks verified 1,872 exported
hashes, 440 JSON files, and 103 documentation links. No obsolete `results/`
directory remains; private captures and runtime binaries are excluded from Git.
The retained mock matrix is machinery validation, not model evaluation.
The refreshed runtime, instruction-loading, contained-grading, telemetry, and
cleanup checks are recorded separately in the [refresh report](preflight-refresh-20261225.md).
Package versions are unchanged; the current dependency inventory removes three
historical duplicate entries and has a new recorded checksum.

Before step 5:

1. Review exact source/context/scorer/configuration hashes and the 36-run schedule.
2. Create the freeze record under `ledger/` without model calls. Changing
   configuration bytes, including `freeze.complete`, requires a matching preflight record.
3. Obtain separate scored-run approval and run serially.
4. Preserve incomplete/invalid attempts and missing measurements explicitly.

## Local Commands

```powershell
python -m pip install -e .
python -m pytest -q
context-poc matrix --experiment-id preview
context-poc pilot --backend mock --experiment-id local-smoke
context-poc report --batch "ledger\local-smoke"
```

Use a new experiment ID for every execution. Reports are written to
`reports/<experiment_id>.md`; batch evidence is never overwritten.
