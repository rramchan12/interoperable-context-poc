# Interoperable Context Experiment - Results Template

**Not run. All result cells are intentionally unpopulated.** Replace this notice
only when frozen inputs and finalized evidence exist. Do not use the prior
study's numbers as observations from this experiment.

## Scope

This extends the earlier Minimal Harness (MH)/Prescriptive Harness (PH) evaluation to two models.
The planned experiment has 36 runs: two models, three harness-guidance conditions, two
tasks, and three repetitions. Both models use the same GitHub Copilot CLI,
fixtures, tools, and budgets. MH is checked on A only and moves unchanged to B.
PH extends the earlier S2 historical-guidance treatment.
Evidence IDs remain `none`, `lean`, and `accumulated`; payloads are adapted, not
byte-identical prior-study harnesses.

Before reporting results, record:

- Experiment ID and frozen input/evidence references: pending.
- Exact A/B model IDs, runtime versions, and reasoning setting: pending.
- Completed, timed-out, not-scored, and replacement run counts: pending.
- Pilot exclusions, interventions, deviations, and missing data: pending.

## Aggregate Results

Use the same scorecard as the [README](../README.md). Task passes means all hidden
functional tests pass. Convention followed means all new T2 errors use the
required prefix; it is separate from task success.

There are three planned runs per row. Enter success and convention counts out of
scored runs, normally three. Show any not-scored runs and their reasons. Time,
tokens, tools, and stale-rule detours use the median; retain individual values
and available-run counts in the supporting run table.

| Task | Model | Harness guidance | Task passes | Convention followed | Median time | Median tokens | Median tools | Median stale-rule detours |
|---|---|---|---|---|---|---|---|---|
| T1 | A | None | | Not applicable | | | | |
| T1 | A | MH | | Not applicable | | | | |
| T1 | A | PH | | Not applicable | | | | |
| T1 | B | None | | Not applicable | | | | |
| T1 | B | MH | | Not applicable | | | | |
| T1 | B | PH | | Not applicable | | | | |
| T2 | A | None | | | | | | |
| T2 | A | MH | | | | | | |
| T2 | A | PH | | | | | | |
| T2 | B | None | | | | | | |
| T2 | B | MH | | | | | | |
| T2 | B | PH | | | | | | |

## Guidance Observations

Describe the implementation choices and actual stale actions with code or
transcript references. Do not assign a conflict-resolution grade.

| Task | Model / harness guidance | Helper or inline? | Counter or no Counter? | Stale actions observed | Evidence |
|---|---|---|---|---|---|
| T1 | | | | | |
| T2 | | | Not applicable | | |

Keep mixed, neither, and unclear choices visible. Changelog, plan, and review
artifacts can explain extra work without becoming additional scores.

## Relative Result

Answer these questions using the table above:

- Did either guidance configuration improve convention-following over None on A?
- Did the same improvement appear on B?
- How did PH differ from MH in task success,
  convention-following, time, tokens, tools, and stale-rule detours?
- Did the models choose different implementations under the same conflicting
  guidance?

If None already follows the convention, or the selected guidance does not help the source model,
state that there was no demonstrated improvement to transfer. Do not turn a raw
model difference into a portability claim.

## Interpretation

Keep directly observed actions, repeated-run measurements, and interpretation
in separate paragraphs. Lead with the result, even if it is matching behavior
or an inconclusive comparison. No statistical significance or equivalence is
claimed from three repetitions.

## Cost

If reliable cost data is available, state the measured-run count, total cost,
provider source, and conversion date. Otherwise say it was unavailable.

## Article Bridge

Use the [series bridge](article-bridge.md) for the prior evaluation, methods
wording, outline mapping, and publication guardrails. Add the new experiment's
contribution only after its evidence exists:

- Observation worth carrying into the article: pending.
- Supporting counts and run references: pending.
- Engineering recommendation, clearly separated from the finding: pending.

Possible figures are task/convention pass counts, per-run time or tokens, and a
small annotated example of a stale action or conflict choice. Generate them from
final evidence, never placeholders.

## Limitations

Small author-created Python tasks; two models within one CLI; three repetitions;
source-only tuning; bundled historical guidance; manual adjudication where code
is ambiguous; shared-machine effects. No knowledge-base, skill, memory,
cross-runtime, artifact-trust, or system-permission experiment.

## Evidence

Derive all result tables from the scored batch's finalized `runs.csv` and per-run evidence,
not manually entered article numbers. Keep publishable run tables under `ledger/`
and interpretation under `reports/`, after reviewing records for sensitive or unrelated data.
