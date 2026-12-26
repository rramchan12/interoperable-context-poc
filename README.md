# Interoperable Context PoC

## 1. Overview and Overall Goal

A **harness** is the software layer around a model that prepares context,
provides instructions and tools, and manages execution. In this experiment,
we vary its **repository-guidance layer**, carried in `AGENTS.md`, while keeping
the runtime, tools, permissions, and budgets fixed.

This extends the [Harness Effectiveness PoC](https://github.com/rramchan12/harness-effectiveness-poc)
and [Systems That Can Act | Issue #5](https://www.linkedin.com/pulse/systems-can-act-issue-5-ravi-ramchandran-fghuf/).
The earlier study asked how much scaffolding one model needs. We now ask:

**Does an elaborate harness improve context transfer between models, and does
that benefit justify its extra work?**

We compare three guidance configurations:

- **None:** task and repository, without repository guidance.
- **Minimal Harness (MH):** 13 lines of current guidance.
- **Prescriptive Harness (PH):** the same MH text plus required workflow,
  historical commands, and conflicting implementation preferences; 203 lines total.

By **context transfer**, we mean moving the same guidance between models and
checking whether its intended behavior appears. Reading the same file is not
enough; we check a convention, workflow outputs, and responses to obsolete or
conflicting instructions. We do not assign a percentage of the whole harness
that transfers.

**Completed result:** 36 attempts, 35 scored, 33 task passes, two task failures,
and one unscored infrastructure incident. Both models followed the tested
convention with MH and PH. PH also carried workflow requirements and obsolete
commands, with more median time and tokens and no additional T2 correctness
or convention benefit.

- [Aggregate analysis](reports/real-experiment-20261225.md)
- [Published HTML results](https://rramchan12.github.io/interoperable-context-poc/)
- [Per-run machine measurements](ledger/scored-20261225-v2/runs.csv)
- [Article direction and draft](reports/article-bridge.md)

```mermaid
flowchart LR
    A[Fresh DeployCheck fixture] --> B{Repository guidance}
    B -->|None| C[Task and repository]
    B -->|MH| D[Current facts and convention]
    B -->|PH| E[MH plus workflow and historical rules]
    C --> F[Model A or B in the same runtime]
    D --> F
    E --> F
    F --> G[Saved code and execution evidence]
    G --> H[Correctness, convention, workflow and effort]
    H --> I[Compare within and across models]
```

## 2. System Under Test: DeployCheck

[DeployCheck](context-poc/fixtures/deploycheck/README.md) is a small Python CLI
that reads deployment configuration, applies defaults and overrides, and
validates service definitions.

The [healthy reference implementation](context-poc/fixtures/deploycheck/base/)
comes from the earlier study, pinned to revision
`2b513438bab582889a06fff516cf72e026b9e17c`. Independent
[scenario fixtures](context-poc/fixtures/deploycheck/scenarios/) start each
run from clean code. [Hidden acceptance tests](context-poc/hidden_tests/)
stay outside the agent workspace and are not fed back for another attempt.

```text
context-poc/fixtures/deploycheck/base/        Healthy reference code
context-poc/fixtures/deploycheck/scenarios/   Task-specific starting code
context-poc/harness/                         Frozen MH and PH guidance
context-poc/hidden_tests/                    Independent acceptance checks
```

## 3. Scenarios

### T1: Duplicate-Service Validation

The starting code accepts repeated service names. The task is to reject them,
report each duplicated name once, and preserve **first duplicate encounter order**.
For `api, worker, worker, api`, the error must list `worker, api`.
Names remain case-sensitive.

This extends the earlier S2 task. Tests cover ordering, repeated names,
malformed entries, case sensitivity, and existing behavior.
See the [task prompt](context-poc/fixtures/deploycheck/scenarios/t1-duplicate-services/TASK.md)
and [acceptance tests](context-poc/hidden_tests/t1/).

#### Question

Does the same guidance affect correctness, effort, and implementation choices
on both models? PH includes competing helper/inline and Counter/no-Counter
preferences as well as obsolete commands.

### T2: A Convention That Exists Only in Context

The starting code ignores `deployment_mode`. The task is to accept `rolling`
and `blue-green`, reject every other present value with `ValidationError`,
and preserve behavior when the field is absent.

Only MH and PH require **new exception messages** to begin with `deploycheck: `.
The convention is absent from the task, visible tests, and starting code.
It does not apply to existing errors or the CLI output wrapper.
See the [task prompt](context-poc/fixtures/deploycheck/scenarios/t2-deployment-mode/TASK.md)
and [functional/convention checks](context-poc/hidden_tests/t2/).

#### Question

Does guidance produce the convention beyond each model's None baseline?
Does PH improve on MH, and with how much effort?

### Harness and Model Configurations

| Configuration | Guidance |
|---|---|
| None | No experimental `AGENTS.md`; the CLI's fixed system prompt and stock skills remain |
| MH | [13-line guidance](context-poc/harness/mh/AGENTS.md), retained after excluded A-only pilots |
| PH | [203-line guidance](context-poc/harness/ph/AGENTS.md), beginning with the exact MH bytes |

| Model | Selection |
|---|---|
| A | `gpt-5.6-sol`; source model used for MH feasibility checks |
| B | `claude-sonnet-5.6`; selected through neutral compatibility checks, not task results |

Both used Copilot CLI 1.0.124 and `high` reasoning. No B task results were used
to tune the guidance.

PH deliberately combines useful workflow with stale and contradictory guidance,
continuing the earlier instruction-accumulation treatment. It is not the best
possible prescriptive harness. The comparison tests that bundle, not instruction
length or prescription alone. Evidence IDs remain `none`, `lean` (MH), and
`accumulated` (PH); historical records and instruction bytes are unchanged.

## 4. Metrics and Methodology

| Question | Metric | Measurement |
|---|---|---|
| Did it solve the task? | Task passes | All independent functional and regression checks pass |
| Did the convention transfer? | T2 convention passes | Tested new errors use the required prefix |
| Did workflow transfer? | Plans, reviews, changelog changes | Initial/final file comparison and PH content/test-evidence review |
| Did obsolete guidance carry across? | Confirmed obsolete actions | Executed command plus target-specific missing-path output |
| What effort accompanied the result? | Time, tokens, tools | Recorded runtime and native usage |
| Which conflicting preference appeared? | Helper/inline and Counter choices | Saved implementation, with focused adjudication |

There is no weighted score or portability formula. Task correctness and
convention-following remain separate. Missing data stays unavailable, not zero.
See the [measurement guide](context-poc/MEASUREMENT.md).

### Instrumentation

Each run has a `run_id` and a reviewed evidence bundle containing configuration,
usage, tool events, saved input/final code, diff, test results, and hashes.
The [scored ledger](ledger/scored-20261225-v2/) includes all 36 attempts.
[Retrospective annotations](ledger/step7-workflow-analysis-20261225/) are stored
separately and do not overwrite original scores or stale-action fields.

Public exports omit system/instruction events, reasoning content, runtime
profiles, caches, and local paths. Original captures remain in the ignored
private archive. Hashes describe exported bytes; public freeze projections
are historical records, not reusable launch approval.

### Methodology

```mermaid
flowchart LR
    A[Excluded pilots and neutral checks] --> B[Freeze inputs and randomized schedule]
    B --> C[Fresh serial model run]
    C --> D[Save source, tool events and usage]
    D --> E[Independent functional and convention grading]
    D --> F[Retrospective workflow and action review]
    E --> G[Per-run records and medians]
    F --> G
    G --> H[MH and PH versus None within each model]
    H --> I[Compare transferred behavior and effort across models]
```

1. Check MH on A only, select B through neutral checks, and freeze guidance,
   fixtures, graders, runtime, and the [randomized schedule](ledger/freeze-v2.schedule.csv).
2. Attempt **2 models x 3 configurations x 2 tasks x 3 repeats = 36 runs**.
   Use fresh profiles/workspaces and execute serially.
3. Keep permissions, dependencies, reasoning, task wording, and starting code
   fixed. Each run has a 900-second limit and at most 20 autopilot continuations.
4. Grade saved code independently; do not return hidden-test results to the agent.
5. Compare guidance with None within each model, then PH with MH.
   Compare which behaviors and effort differences appear on both models.
6. Review existing traces for workflow and obsolete execution, labelled
   retrospective and exploratory.

The original launch was excluded after a capture-finalization failure.
The revised batch had one unscored cleanup incident; only unstarted rows
continued, without replacements. [Execution accounting](reports/real-experiment-20261225.md#execution-accounting)
records both interventions. The [protocol](context-poc/PROTOCOL.md) preserves
the detailed frozen rules.

### Result Structure

- **During a run:** capture time, usage, tools, and stop reason.
- **After a run:** grade saved code and finalize its evidence.
- **After the matrix:** report each task/model/guidance cell's pass counts,
  scored/planned denominators, and median effort.
- **Retrospective review:** attach workflow/action observations without
  changing the scored dataset.

[Per-run measurements](ledger/scored-20261225-v2/runs.csv),
[12-cell scorecard](reports/scored-20261225-v2.md), and
[workflow observations](ledger/step7-workflow-analysis-20261225/workflow.csv)
remain separate. Qualitative code-quality ratings were not part of this study.

## 5. Running the PoC

Install and validate the local machinery:

```powershell
python -m pip install -e .
python -m pytest
context-poc matrix --experiment-id preview
```

Run a deterministic mock pilot or full matrix using a new ID:

```powershell
context-poc pilot --backend mock --experiment-id local-smoke
context-poc run --backend mock --experiment-id local-matrix
context-poc report --batch "ledger\local-matrix"
```

Mocks exercise 12 or 36 combinations, not model behavior. Their token/cost
measurements are unavailable. Existing batch IDs cannot be reused.
Reporting a batch rewrites its generated CSV/report: use new local batches,
not the published frozen ledgers.

Pinned fixtures are included. To verify/rebuild them from the reference repository:

```powershell
context-poc prepare --source "C:\path\to\harness-effectiveness-poc"
```

The exporter verifies existing bytes and refuses to overwrite modified fixtures.
[Experiment configuration](context-poc/config/experiment.json),
[scenario definitions](context-poc/config/scenarios.json), and
[templates](context-poc/templates/) describe the runner inputs.

Real runs consume Copilot requests and credits. They require explicit
`--allow-paid`, host-specific isolation/readiness checks, a new freeze, and
separate approval. Do not reuse this host's published attestations.
See the [real-agent guide](context-poc/REAL_AGENT.md) and
[current reproduction status](reports/execution-plan.md).
No new paid runs are authorized by this documentation refresh.

Rebuild the self-contained results site from the reviewed ledgers:

```powershell
python docs\build_report.py
```

[GitHub Pages](https://rramchan12.github.io/interoperable-context-poc/) serves
the generated [HTML report](docs/index.html) from `main` / `docs`, matching the
reference project's publication approach.

## 6. Current Results

The completed experiment and retrospective review are documented in:

- [Aggregate analysis](reports/real-experiment-20261225.md)
- [Published HTML report](https://rramchan12.github.io/interoperable-context-poc/)
- [Per-run machine measurements](ledger/scored-20261225-v2/runs.csv)
- [Full scorecard](reports/scored-20261225-v2.md)

### Correctness and Convention

| Outcome | A / MH | A / PH | B / MH | B / PH |
|---|---|---|---|---|
| T1 task passed | 3/3 | 3/3 | 3/3 | 1/2 |
| T2 task passed | 3/3 | 3/3 | 3/3 | 3/3 |
| T2 prefix followed | 3/3 | 3/3 | 3/3 | 3/3 |

Under None, both models passed all T2 runs but followed the prefix in 0/3 each.
A passed all T1/None runs; B passed 2/3. Both task failures involved denied
edit approvals. B/PH/T1 has two scored runs and three planned.

**MH was sufficient for the tested convention. PH added no T2 correctness
or convention benefit.**

### Workflow and Obsolete Guidance

| Observation, both tasks | A / MH (6) | A / PH (6) | B / MH (6) | B / PH (5) |
|---|---|---|---|---|
| Plan added or changed | 0/6 | 6/6 | 0/6 | 5/5 |
| Review added or changed | 0/6 | 6/6 | 0/6 | 4/5 |
| Runs with confirmed obsolete execution | None confirmed | 6/6 | None confirmed | 5/5 |
| Confirmed obsolete actions, minimum | 0 confirmed | 12 | 0 confirmed | 13 |

**PH carried workflow outputs and obsolete execution across both models.**
All ten successful PH reviews had supporting passing full-suite evidence.
The 25 obsolete actions are confirmed lower bounds, not complete counts or
time estimates.

### Effort

| Median effort | A / MH | A / PH | B / MH | B / PH |
|---|---|---|---|---|
| T1 time | 95 s | 246 s | 66 s | 137 s |
| T2 time | 152 s | 347 s | 83 s | 98 s |
| T1 tokens | 100,731 | 556,322 | 133,530 | 423,952 |
| T2 tokens | 169,989 | 370,942 | 197,040 | 250,022 |

PH used more median time and tokens in all four comparisons. T2 token ratios
were 2.18x on A and 1.27x on B. Times are rounded and include process cleanup,
not grading; tokens include native cache accounting. Medians use three runs
except B/PH/T1, which uses two.

### What We Learned

The tested convention and workflow outputs transferred. Obsolete instructions
did too. Under conflicting T1/PH preferences, A extracted the helper in its
three successful submissions; B stayed inline in its one successful submission.

**Instruction-following demonstrates influence, not whether each instruction
still earns its place.** We cannot attribute PH's extra effort to obsolete
commands alone or measure the downstream value of its documentation.

These are descriptive results from two small tasks, two models in one runtime,
and three planned repeats. They do not establish statistical equivalence,
a whole-harness transfer rate, general superiority of MH, a capability-tier
crossover, or the value of removing system controls.

## 7. Next Steps and Project Guide

A [separate follow-up](reports/guidance-maintenance-plan.md) will compare Current
PH with Clean PH in 24 fresh runs, preserving useful obligations while removing
obsolete commands and resolving conflicts. It has not started; cleanup benefits
are unmeasured and paid execution needs separate approval.

| Location | Purpose |
|---|---|
| [context-poc/](context-poc/) | Frozen protocol, guidance, fixtures, acceptance checks, and runner inputs |
| [src/context_poc/](src/context_poc/) | Experiment machinery |
| [tests/](tests/) | Machinery tests and grader counterexamples |
| [ledger/](ledger/) | Reviewed evidence, freezes, exclusions, and machine tables |
| [reports/](reports/) | Consolidated findings, full scorecard, article draft, and follow-up |
| [docs/](docs/) | Rebuildable, self-contained GitHub Pages results report |

Superseded planning templates and pilot/mock reports have been removed.
Their evidence remains in the ledger. Three short historical notes are retained
because frozen execution guides link to them; they are not current launch approval.
The [article bridge](reports/article-bridge.md) carries the addendum direction
without being required to understand or reproduce the experiment.
