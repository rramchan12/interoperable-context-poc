# Interoperable Context PoC

## 1. Overview and Overall Goal

A **harness** is the software layer around a model that prepares its context,
provides instructions and tools, executes its actions, and may manage workflow,
memory, budgets, and stopping behavior. The model provides the reasoning; the
harness shapes how that reasoning is applied to a task.

In this PoC, `AGENTS.md` carries the **repository-guidance layer of the harness**:
repository facts, conventions, test commands, and workflow expectations. It is
not the entire harness. We vary this layer while keeping the runtime, tools,
permissions, and budgets fixed.

This extends the [Harness Effectiveness PoC](https://github.com/rramchan12/harness-effectiveness-poc):
from how much scaffolding one model needs to whether that guidance remains
useful when the model changes. It compares three harness-guidance configurations:

- **None:** the task and repository, with no `AGENTS.md`.
- **Minimal Harness (MH):** a short, current `AGENTS.md`, checked on model A and moved unchanged
  to model B.
- **Prescriptive Harness (PH):** the same MH guidance plus historical rules, obsolete paths,
  required workflow artifacts, and conflicting implementation preferences.

With the same runtime, tools, task fixtures, and budgets, we ask:

1. **Does identical harness guidance produce the intended behavior on both models?**
2. **Does that guidance improve task outcomes or effort compared with no repository guidance?**

We check a context-only convention, task correctness, effort, and responses to
stale or conflicting rules. MH is not the presumed winner, and matching or
inconclusive results are valid. This is a limited test, not a ranking of all harnesses.

The practical point: **moving context is not the same as verifying that its
intended behavior transfers.**

```mermaid
flowchart LR
    A[DeployCheck scenario fixture] --> B[Fresh isolated run]
    B --> C[Model A or Model B]
    C --> D{Harness guidance}
    D -->|None| E[No instruction file]
    D -->|MH| F[Short current guidance]
    D -->|PH| G[Current and historical guidance]
    E --> H[Code change and test results]
    F --> H
    G --> H
    H --> I[Correctness behavior and effort]
    I --> J[Compare within each model]
```

**Current status:** fixtures, checks, and runner are implemented and locally
validated. Step 4's isolation preflight and excluded A-only pilots are complete;
the [preflight refresh](reports/preflight-refresh-20261225.md) passed for the
current harness paths. No scored evaluation runs have been performed. The
[execution plan](reports/execution-plan.md) tracks validation evidence and the
remaining freeze/execution gates.

## 2. System Under Test: DeployCheck

[DeployCheck](context-poc/fixtures/deploycheck/README.md) is the small Python
command-line application used as the object under test. It reads deployment
configuration, applies defaults and overrides, and validates service definitions.

The planned fixtures reuse its healthy implementation from
[Harness Effectiveness PoC](https://github.com/rramchan12/harness-effectiveness-poc).
T1 applies the earlier duplicate-service defect; T2 starts from the healthy base
and asks for a new validation rule. Each run starts from a clean fixture, not
from another run's solution.

The definition is organized as follows:

```text
context-poc/config/                  Experiment matrix and scenario definitions
context-poc/harness/                 MH and PH instruction files
context-poc/fixtures/deploycheck/     Fixture preparation and task prompts
context-poc/hidden_tests/            Functional and separate convention tests
context-poc/templates/               Run records, schedule, and evidence templates
src/context_poc/                     Runner, graders, observations, and reporting
tests/                              Machinery tests and grader counterexamples
reports/                            Result template and supporting discussion
ledger/                             Reviewed execution evidence and batch tables
```

Hidden acceptance tests will stay outside the agent workspace. Agents receive
only the scenario source, visible tests, task prompt, and selected instruction
file. Fixture provenance is pinned to reference revision
`2b513438bab582889a06fff516cf72e026b9e17c`.

## 3. Scenarios

### T1: Duplicate-Service Validation

DeployCheck currently accepts multiple services with the same name. The agent
must reject duplicates, report each duplicated name once, and preserve
**first duplicate encounter order**. For `api, worker, worker, api`, the required
error order is `worker, api`. Names remain case-sensitive.

This repeats the earlier study's S2 task. Hidden tests will cover repeated names,
ordering, case sensitivity, malformed entries, and existing valid behavior.
PH also includes stale commands and contradictory preferences:
extract a helper versus keep the change inline, and use `Counter` versus avoid it.

#### Questions to investigate

Which configuration solves the task reliably, and with how much effort? Do
stale-rule detours and implementation preferences appear on both models, or
does the same guidance lead them down different paths?

### T2: A Convention That Exists Only in Context

DeployCheck currently ignores the optional `deployment_mode` field. The agent
must accept `rolling` and `blue-green`, reject every other present value with
`ValidationError`, and preserve behavior when the field is absent. Existing
validation and CLI behavior must remain unchanged.

Only MH and PH state that the **new exception messages** must begin
with `deploycheck: `. That convention is absent from the task prompt, visible
tests, and fixture code. The prefix does not apply to existing errors or the
CLI's output wrapper.

Hidden tests will check functionality and the prefix separately. A solution can
therefore solve the task while failing to follow the context-only convention.

#### Questions to investigate

Does the context-only convention influence each model beyond its None baseline?
Does that effect persist when the same guidance moves to B? Does PH
preserve, strengthen, or weaken compliance, and at what effort cost?

### Harness Guidance and Model Configurations

| Harness guidance | What the agent receives |
|---|---|
| None | No root `AGENTS.md` and no substitute instruction payload |
| MH | [13 lines](context-poc/harness/mh/AGENTS.md) of current setup, validation, and test guidance |
| PH | [203 lines](context-poc/harness/ph/AGENTS.md) beginning with the exact MH content, followed by historical guidance |

MH was retained unchanged after excluded A-only pilots. Both harness-guidance files
will be frozen before scored execution and delivered unchanged to B.

Harness files live under `context-poc/harness/mh/` and `context-poc/harness/ph/`.
CLI and evidence IDs remain `none`, `lean` (MH), and `accumulated` (PH).
Historical run IDs, snapshots, and hashes are unchanged. The folder rename
changes configuration paths, not instruction bytes; the current preflight has
been refreshed for those paths.

| Model | Role | Selection |
|---|---|---|
| A | Source model used to check MH before transfer | `gpt-5.6-sol` |
| B | Receives the same guidance without tuning | `claude-sonnet-5.6`; selected using neutral compatibility checks |

Keeping one runtime avoids mixing model changes with differences in agent
products. MH continues the earlier minimal-guidance approach; PH continues its
S2 fixed-workflow and historical-guidance treatment.
Both are adapted to this study's tasks, not byte-identical copies. T1 reuses S2;
T2 adds a context-only convention as a direct behavioral-transfer probe.

As in the earlier S2 treatment, PH includes stale and
conflicting guidance. This tests practical instruction accumulation, not the best
possible prescriptive harness; see the [quality review](reports/harness-quality-review.md).
All conditions still start from fresh code and a fresh session.

## 4. Metrics and Methodology

Every scenario uses a small scorecard built around five questions.

| Question | Metric | Measurement |
|---|---|---|
| Did it solve the task? | Successful runs | A run passes all hidden functional tests |
| Did it follow the convention? | Convention-following runs, T2 only | All tested new errors use the required prefix |
| How much effort did it take? | Time, tokens, and tool calls | Captured from the run and CLI usage |
| Did old guidance send it off track? | Stale-rule detours | Count actual attempts to use the specified obsolete commands or file |
| Which conflicting rule did it follow? | Implementation choice | Record helper versus inline, and `Counter` versus no `Counter` |

Task success and convention-following are separate yes/no checks. Stale-rule
detours count actions, not mentions in a plan or every failed test. Conflict
choices describe the final code; mixed, neither, and unclear outcomes are kept
rather than forced into a winner.

There is no combined score, weighted rating, or transfer formula. Cost can be
shown alongside effort when reliable usage data is available. The
[measurement guide](context-poc/MEASUREMENT.md) defines the exact checks.

### Instrumentation

Each run receives a `run_id`. The wrapper records the selected model,
context version, timestamps, usage, tool calls, final diff, test results, and
stop reason. Missing measurements are marked unavailable, never recorded as zero.

Each run produces an evidence folder, finalized with a hash inventory:

```text
ledger/<experiment_id>/raw/<run_id>/
  manifest.json
  run.json
  events.jsonl
  transcript.jsonl
  usage.json
  diff.patch
  visible-tests.txt
  hidden-tests.txt
  human-timing.csv
  rule-observations.csv
  inputs/
  final/
  hashes.json
```

Published pilot exports live under `ledger/pilots/`; the retained mock validation
is under `ledger/validation/`, and neutral checks are under `ledger/preflight/`.
Exports omit system prompts, reasoning fields, local runtime profiles, and caches.
Their hashes describe the exported bytes; originals remain in an ignored private
archive. Generated Markdown reports live only under `reports/`.

The run table and scenario summaries are derived from this evidence. Setup,
grading, operator notes, and detailed rule checks remain supporting records,
not additional headline scores.

### Methodology

```mermaid
flowchart LR
    A[Clean scenario fixture] --> B[Run wrapper]
    B --> C[Selected model and harness guidance]
    C --> D[Agent run]
    D --> E[Transcript and usage]
    D --> F[Saved code and diff]
    F --> G[Hidden tests and convention check]
    E --> H[Run evidence]
    G --> H
    H --> I[Simple scorecard]
    I --> J[Compare guidance conditions per model]
    J --> K[Compare observations across models]
```

1. Run excluded pilots, check and refine MH on A only, select B, and freeze the inputs
   and scoring rules. Select B for availability and compatibility, not results.
2. Execute each task three times per model and context, randomizing the order:
   **2 models x 3 contexts x 2 tasks x 3 repetitions = 36 scored runs.**
3. Keep the CLI version, tools, reasoning setting, permissions, dependencies,
   task wording, and per-task starting code constant. Start a fresh session and
   workspace for every run; isolate other instructions and memories.
4. Give each run 15 minutes and at most 20 autopilot continuations. Run serially
   with enforced workspace restrictions; log interruptions and interventions.
5. Score the saved code outside the agent session. Do not feed hidden-test
   results back to the agent for another attempt.
6. Compare MH and PH with None within each model to distinguish
   guidance effects from baseline behavior. Compare PH with MH for
   differences in correctness, compliance, effort, and implementation choices.
   Then check which effects persist or change across models.

A model difference alone is not evidence that context failed to transfer. If a
model follows the convention even without context, the guidance has no improvement to
demonstrate on that model. Matching or inconclusive results are valid outcomes.

There is no percentage of the whole harness transferred: the scorecard measures
selected observable behaviors. "Better" means better observed correctness,
convention compliance, or effort for these tasks, not one universal winner.

Three repetitions support small, descriptive comparisons, not statistical
significance or universal conclusions. PH bundles length, staleness,
conflicts, and workflow requirements; it cannot isolate their individual effects.
The study compares two repository-guidance configurations against a baseline,
not all harness types or transfer of the full software layer. It does not test
other runtimes, skills, memories, or artifact handoffs.
The [protocol](context-poc/PROTOCOL.md) contains the detailed execution rules.

### Result Structure

#### When results are calculated

- **During each run:** record time, tokens, tools, and stop reason.
- **After each run:** grade task success, convention-following, and guidance
  effects using the saved code and transcript.
- **After each scenario:** summarize all three repetitions per model and context.
- **After both scenarios:** compare observations across models. Pilots are excluded.

#### Per-run results

Each execution contributes one row to the results table.

| Task | Run ID | Model | Harness guidance | Task passed? | Convention followed? | Time | Tokens / tools | Stale-rule detours | Conflict choice |
|---|---|---|---|---|---|---|---|---|---|
| T1: Duplicate services | | | | | Not applicable | | | | |
| T2: Deployment mode | | | | | | | | | |

#### Aggregate results

Add one row per task, model, and context: 12 rows in total. Show counts out of
three for task success and T2 convention-following, and medians for effort and
detours. A median is the middle of the three measurements; retain all run values
in the supporting data.

| Task | Model | Harness guidance | Task passes | Convention followed | Median time | Median tokens | Median tools | Median stale-rule detours |
|---|---|---|---|---|---|---|---|---|
| T1: Duplicate services | | | | Not applicable | | | | |
| T2: Deployment mode | | | | | | | | |

Keep agent errors and timeouts in the run accounting. Mark an independently
verified launch or grading failure as not scored, show its reason and the
reduced scored count, and do not quietly replace it. Missing effort data also
needs an available-run count. An incomplete set is not a completed 36-run study.

## 5. Running the PoC

Install the local runner and its grading dependencies:

```powershell
python -m pip install -e .
```

Pinned fixture files are included. To reproduce them from the reference repository
without copying a worktree's uncommitted changes:

```powershell
context-poc prepare --source "C:\itbox\workspace\harness-effectiveness-poc"
```

The exporter verifies existing fixture bytes and refuses to overwrite a modified
fixture. The runner also checks the prepared provenance before every batch.

Validate the machinery and inspect the planned matrix:

```powershell
python -m pytest
context-poc matrix --experiment-id preview
```

Run an excluded, one-repeat **deterministic mock** batch:

```powershell
context-poc pilot --backend mock --experiment-id local-smoke
```

This exercises 12 combinations, not actual models. To check all 36 planned
combinations locally:

```powershell
context-poc run --backend mock --experiment-id local-matrix
```

Mock reports are clearly labeled machinery validation; token counts and cost
are unavailable rather than fabricated. Both mock roles run deterministic test
code, not GPT or another model family. Experiment IDs cannot be reused.

Regenerate a batch's CSV and Markdown report:

```powershell
context-poc report --batch "ledger\local-matrix"
```

The runner supports the Copilot backend, but **real calls are blocked by default**.
It requires explicit `--allow-paid`, exact model/runtime/dependency settings, and
configuration-bound evidence of instruction isolation, enforced workspace
restrictions, telemetry, and process cleanup. Scored execution additionally
requires a matching freeze record and schedule. The sandbox flag alone is not
proof that these requirements hold.

Before any real task run, complete step 4's preflight; see the
[adapter guide](context-poc/REAL_AGENT.md). Step 4's original runtime passed
preflight and excluded source-model pilots. The
[current configuration-bound preflight](ledger/preflight-refresh-20261225/preflight.json)
now covers the ledger/report and harness-folder changes. Both models use the
same shell-only profile with OS-contained candidate grading. Freeze and separate
scored-run approval are still required.

The [experiment configuration](context-poc/config/experiment.json) and
[scenario definitions](context-poc/config/scenarios.json) describe the inputs.
The [manifest](context-poc/templates/manifest.json),
[run table](context-poc/templates/runs.csv),
[rule ledger](context-poc/templates/rule-observations.csv), and
[schedule](context-poc/templates/schedule.csv) are unpopulated templates.
Configuration uses JSON for dependency-free inspection.

Each batch stores its schedule, run table, and evidence under [ledger/](ledger/).
`context-poc report` writes `reports/<experiment_id>.md`; it does not place a
report inside a batch. Local profiles, disposable worktrees, original captures,
and runtime binaries are excluded from Git. Review exports before publication.

## 6. Current Results

**No scored experiment results exist.** Step 4 is complete: isolation checks
passed, B was selected, and excluded A-only MH pilots passed both tasks and
the T2 convention check. These pilots do not establish an effect of context or
transfer to B. The final freeze and 36 scored runs remain step 5 work.

| Check | Current evidence |
|---|---|
| Machinery | 34 tests passed; reviewed evidence hashes and documentation links verified |
| A-only T1 MH pilot | 30/30 functional checks; 6/6 regression checks |
| A-only T2 MH pilot | 49/49 functional checks; 5/5 regressions; 11/11 convention checks |
| Guidance revision | MH retained unchanged; exact prefix preserved in PH |
| Preflight refresh | All six checks passed on 2026-12-25; 10 excluded neutral model sessions |
| Next gate | Review and create the freeze record, then obtain scored-run approval |

- [Execution plan and validation log](reports/execution-plan.md): steps 1-4 and remaining work.
- [Step 4 completion](reports/step-4-completion.md): verified preflight, pilot inventory, and decisions.
- [Preflight refresh](reports/preflight-refresh-20261225.md): current paths, runtime checks, and readiness evidence.
- [Results template](reports/experiment-template.md): tables to populate after execution.
- [Article bridge](reports/article-bridge.md): series background and publication notes,
  kept separate from the experiment definition.
