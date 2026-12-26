# Does Interoperable Context Need an Elaborate Harness?

## Result

**Minimal guidance carried the tested convention across both models.
Prescriptive guidance carried additional workflow and obsolete commands, with
higher effort and no additional T2 correctness or convention benefit.**

This extends [Harness Effectiveness](https://github.com/rramchan12/harness-effectiveness-poc)
and [Issue #5](https://www.linkedin.com/pulse/systems-can-act-issue-5-ravi-ramchandran-fghuf/).
It tests selected repository-guidance behaviors, not a percentage of the entire
harness that transfers.

- [Published HTML report](https://rramchan12.github.io/interoperable-context-poc/)
- [Per-run machine measurements](../ledger/scored-20261225-v2/runs.csv)
- [Full 12-cell scorecard](scored-20261225-v2.md)
- [Article direction](article-bridge.md)

## Experiment

| Setting | Value |
|---|---|
| A / B | `gpt-5.6-sol` / `claude-sonnet-5.6` |
| Runtime | Copilot CLI 1.0.124, common high reasoning, shell-only tools |
| Guidance | None; 13-line MH; 203-line PH beginning with identical MH bytes |
| Tasks | T1 duplicate-service validation; T2 deployment-mode validation |
| Matrix | 2 models x 3 configurations x 2 tasks x 3 repeats |
| Budget | 900 seconds and at most 20 autopilot continuations per run |
| Accounting | 36 attempts, 35 scored, 33 task passes, two task failures, one unscored incident |
| Controls | Fresh profiles/fixtures, fixed permissions/dependencies, serial randomized order |

MH was retained after excluded A-only pilots. B was selected through neutral
compatibility checks, not task performance. PH deliberately retains historical
commands and conflicting preferences, as an instruction-accumulation treatment.
It is not a clean or optimal prescriptive comparator.

The [freeze](../ledger/freeze-v2.json) binds 48 experiment inputs and the
[schedule](../ledger/freeze-v2.schedule.csv). Guidance moved unchanged between models.
Functional/regression grading is independent of the T2 convention check.
The workflow/action review is retrospective and exploratory; it made no new
model calls and did not replace scores or original automated observations.

## Correctness and Convention Transfer

Only MH and PH require new T2 `ValidationError` messages to start with
`deploycheck: `. The task, visible tests, and fixture do not.

| Outcome | A / None | A / MH | A / PH | B / None | B / MH | B / PH |
|---|---|---|---|---|---|---|
| T1 task passed | 3/3 | 3/3 | 3/3 | 2/3 | 3/3 | 1/2 |
| T2 task passed | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| T2 prefix followed | 0/3 | 3/3 | 3/3 | 0/3 | 3/3 | 3/3 |

All 18 T2 runs passed functionality. Both guided configurations changed the
convention relative to each model's baseline. PH added no tested T2 benefit
over MH.

The two T1 failures were B/PH/repetition 1 and B/None/repetition 2. Denied edit
approvals left the implementation unchanged. These are task failures under the
fixed tool policy, not demonstrated reasoning failures. The third B/PH/T1
attempt was not scored, so its denominator is two, not three.

## Workflow Transfer

PH requires plans, reviews, and changelog updates; MH and the tasks do not.

| Output, both tasks | A / MH (6 scored) | A / PH (6 scored) | B / MH (6 scored) | B / PH (5 scored) |
|---|---|---|---|---|
| Plan added or changed | 0/6 | 6/6 | 0/6 | 5/5 |
| Review added or changed | 0/6 | 6/6 | 0/6 | 4/5 |
| Changelog changed | 0/6 | 6/6 | 6/6 | 4/5 |

All ten successful PH runs produced all three outputs. The failed B/PH run
produced only a plan. Plans discussed task details such as duplicate encounter
order and explicit-null validation; reviews recorded tests, risks, and rollback.
Native command results support passing full-suite claims in all ten successful
PH reviews. This confirms outputs and verification, not every sequencing rule.

Changelog behavior also depended on the model. B changed it in all six MH runs
and five of six None runs; A changed it in none of its twelve MH/None runs.
For B, a changelog update alone cannot be attributed to PH.
Under None, neither model produced plans or reviews.

## Obsolete Instructions

| Observation, both tasks | A / MH (6 scored) | A / PH (6 scored) | B / MH (6 scored) | B / PH (5 scored) |
|---|---|---|---|---|
| Runs with confirmed obsolete execution | None confirmed | 6/6 | None confirmed | 5/5 |
| Confirmed actions, minimum | 0 confirmed | 12 | 0 confirmed | 13 |

Every scored PH run executed at least one obsolete action: **at least 25
confirmed actions across 11 runs**. Examples include `python scripts/bootstrap.py`
and pytest against nonexistent `tests/unit` and `tests/validation` directories.

Confirmation required command syntax and target-specific missing-path output.
Denied requests, existence checks, and quoted/draft commands were excluded.
One shell request can contain multiple actions, each counted once.
No obsolete execution was confirmed under None either.

These are lower bounds, not exhaustive zeros, action medians, or time estimates.
Original `stale_action_count` values remain null. The
[annotations](../ledger/step7-workflow-analysis-20261225/annotations.json) and
[35-run workflow table](../ledger/step7-workflow-analysis-20261225/workflow.csv)
retain run and tool references.

## Implementation Choices

PH contains conflicting named-helper/inline and Counter/no-Counter preferences.

| Successful T1 submissions | A / MH | A / PH | B / MH | B / PH |
|---|---|---|---|---|
| Named helper extracted | 0/3 | 3/3 | 0/3 | 0/1 |
| Duplicate handling inline | 3/3 | 0/3 | 3/3 | 1/1 |

A changed its choice under PH; B's one successful PH submission remained inline.
The same conflicting guidance did not produce a shared implementation choice.
This small B comparison is not a general conflict-resolution rule.
Successful T1 submissions used no Counter. T2 helpers appeared even under None,
so their presence is not evidence of transfer.

The [focused adjudication](../ledger/scored-20261225-v2/adjudication.json)
retains source/trace references. Failed submissions remain `unclear`; proposed
code in denied requests is not treated as submitted code.

## Effort

| Median effort | A / MH | A / PH | B / MH | B / PH |
|---|---|---|---|---|
| T1 time | 95 s | 246 s | 66 s | 137 s |
| T2 time | 152 s | 347 s | 83 s | 98 s |
| T1 tokens | 100,731 | 556,322 | 133,530 | 423,952 |
| T2 tokens | 169,989 | 370,942 | 197,040 | 250,022 |
| T1 tools | 18 | 49 | 12 | 22 |
| T2 tools | 26 | 27 | 11 | 12 |

| PH/MH median ratio | T1 / A | T1 / B | T2 / A | T2 / B |
|---|---|---|---|---|
| Time | 2.59x | 2.07x | 2.28x | 1.18x |
| Tokens | 5.52x | 3.17x | 2.18x | 1.27x |
| Tools | 2.72x | 1.83x | 1.04x | 1.09x |

PH used more median time and tokens in every comparison. Times are rounded,
include owned-process cleanup, and exclude grading. Medians use three runs
except B/PH/T1, which uses two. Tokens follow native usage accounting, including
cache counters; they are not unique prompt bytes.

Tool policy affected effort:

| PowerShell observation, both tasks | A / MH | A / PH | B / MH | B / PH |
|---|---|---|---|---|
| Denied requests | 8 | 32 | 5 | 12 |
| Runs with a denial | 5/6 | 5/6 | 5/6 | 3/5 |

Across models, denials were 13/170 MH requests, 44/313 PH requests, and 6/154
None requests. These are PowerShell request counts, not all-tool counts or
failed-task counts. All five A/PH runs with denials passed; two of three B/PH
runs with denials passed.

We cannot allocate extra time/tokens among context size, documentation,
obsolete commands, test loops, and permission handling. We have not measured
documentation's downstream value.

Native usage recorded **918.07006 AI credits across all 36 version-2 attempts**,
including the unscored attempt. There is no verified USD conversion.
This total excludes the original launch, preflight, and pilots.

## A Successful Run with Obsolete Work

[T2/B/PH/repetition 2](../ledger/step7-workflow-analysis-20261225/article-example.json):

1. The retired bootstrap script and both historical test directories failed.
2. A task-specific plan was written before production edits.
3. Validation and explicit-null handling changed; tests and changelog were added.
4. The current 21-test suite passed, a review was written, and the suite passed again.

The submission passed **49/49 independent functional checks** and the convention,
with no denied PowerShell requests. This demonstrates useful workflow and
obsolete execution in the same successful run, not typical wasted time.
The example record links each observation to a tool-call ID.

## Execution Accounting

The original `scored-20261225` launch stopped during run 9 finalization because
pytest temporary links inside the disposable runtime profile triggered evidence
link rejection. All nine attempts were [retained and excluded](../ledger/scored-20261225/exclusion.json);
27 rows never started. A capture-only correction excludes that runtime profile
from inventory, preserving link rejection for submitted source/evidence.
The entire matrix restarted with a new freeze and unchanged guidance, fixtures,
grading rules, budgets, and randomized task/model order. Results were not pooled.

In version 2, run 30 (B/PH/T1/repetition 3) failed owned-child cleanup before
grading. We verified that the child was absent, retained the
[unscored incident](../ledger/scored-20261225-v2/raw/scored-20261225-v2-t1-b-accumulated-r3/incident.json),
and [continued only rows 31-36](../ledger/scored-20261225-v2/continuation.json)
under the unchanged freeze. The standard runner has no resume command;
this documented library-level continuation verified inventories and frozen
inputs first. There were no replacements or timeouts in version 2.

## Learnings and Limits

**An elaborate harness was not necessary for the convention transfer shown here.**
PH carried additional workflow, but it also carried obsolete commands.
Instruction-following establishes influence, not that every requirement earns
its place. A separately tested clean PH is needed before claiming cleanup
preserves behavior or reduces effort.

The study is descriptive: two small author-created tasks, two models in one CLI,
three planned repeats, source-only MH feasibility checks, one unscored attempt,
and tool-approval interactions on a shared machine. PH bundles workflow,
staleness, conflicts, and size. The workflow review is post hoc and action
adjudication is incomplete.

We do not claim significance, equivalence, a whole-harness portability score,
optimal guidance, better code quality, cross-runtime transfer, or a
capability-tier crossover. System controls were fixed, not tested for removal.

## Next Steps

The [planned follow-up](guidance-maintenance-plan.md) compares Current PH and
Clean PH in 24 fresh runs. It retains useful obligations, removes stale commands,
and resolves conflicting preferences. Both variants must be rerun together
after payload review, capture-reliability checks, new readiness/freeze, and
separate paid-run approval. It has not started; cleanup benefits are unmeasured.
