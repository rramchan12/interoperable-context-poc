# Interoperable Context PoC

## 1. Overview and Overall Goal

A **context file** gives an agent repository-specific guidance: where code lives,
how to run tests, which conventions matter, and what to avoid. Two models can
read the same file without necessarily following it in the same way.

This proof of concept compares three context configurations:

- **None:** the task and repository, with no `AGENTS.md`.
- **Lean:** a short, current `AGENTS.md`, refined on model A and moved unchanged
  to model B.
- **Accumulated:** the same Lean guidance plus historical rules, obsolete paths,
  required workflow artifacts, and conflicting implementation preferences.

Both models use the same GitHub Copilot CLI runtime, tools, task fixtures, and
budgets. The experiment asks whether useful guidance still works when it moves,
and whether stale or conflicting guidance affects each model differently.

The goal is not to prove that context always transfers badly or that shorter
files are always better. It is to observe what stays consistent, what changes,
and what extra work the instructions introduce.

```mermaid
flowchart LR
    A[DeployCheck scenario fixture] --> B[Fresh isolated run]
    B --> C[Model A or Model B]
    C --> D{Context condition}
    D -->|None| E[No instruction file]
    D -->|Lean| F[Short current guidance]
    D -->|Accumulated| G[Current and historical guidance]
    E --> H[Code change and test results]
    F --> H
    G --> H
    H --> I[Correctness behavior and effort]
    I --> J[Compare within each model]
```

**Current status:** fixtures, checks, and runner are implemented and locally
validated. Step 4's isolation preflight and excluded A-only pilots are complete;
no scored evaluation runs have been performed. The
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
context-poc/conditions/              Lean and Accumulated instruction files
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
Accumulated also introduces stale commands and contradictory preferences:
extract a helper versus keep the change inline, and use `Counter` versus avoid it.

#### Hypothesis

The three conditions may achieve similar correctness. Accumulated is expected
to introduce more stale-rule detours and effort, and the two models may choose
different sides of the same conflicting instructions.

### T2: A Convention That Exists Only in Context

DeployCheck currently ignores the optional `deployment_mode` field. The agent
must accept `rolling` and `blue-green`, reject every other present value with
`ValidationError`, and preserve behavior when the field is absent. Existing
validation and CLI behavior must remain unchanged.

Only Lean and Accumulated state that the **new exception messages** must begin
with `deploycheck: `. That convention is absent from the task prompt, visible
tests, and fixture code. The prefix does not apply to existing errors or the
CLI's output wrapper.

Hidden tests will check functionality and the prefix separately. A solution can
therefore solve the task while failing to follow the context-only convention.

#### Hypothesis

Lean is expected to improve prefix compliance over None. The question is whether
that improvement appears on both models when the file moves unchanged.
Accumulated may retain the useful convention while adding unnecessary work.

### Context and Model Configurations

| Context | What the agent receives |
|---|---|
| None | No root `AGENTS.md` and no substitute instruction payload |
| Lean | [13 lines](context-poc/conditions/lean/AGENTS.md) of current setup, validation, and test guidance |
| Accumulated | [203 lines](context-poc/conditions/accumulated/AGENTS.md) beginning with the exact Lean content, followed by historical guidance |

Lean was retained unchanged after excluded A-only pilots. Both context files
will be frozen before scored execution and delivered unchanged to B.

| Model | Role | Selection |
|---|---|---|
| A | Source model used to refine Lean | `gpt-5.6-sol` |
| B | Receives the same guidance without tuning | `claude-sonnet-5.6`; selected using neutral compatibility checks |

This is a cross-model comparison inside one runtime, not a comparison of agent
products. None, Lean, and Accumulated are new conditions, not renamed versions
of the previous study's Minimal and Prescriptive Harnesses.

Accumulated deliberately includes helper-versus-inline and Counter-versus-no-Counter
preferences in the same file, plus obsolete test/setup paths. These test accumulated
guidance, not an optimized prescriptive harness. See the
[brief quality review](reports/harness-quality-review.md) for the exact conflicts.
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
    B --> C[Selected model and context]
    C --> D[Agent run]
    D --> E[Transcript and usage]
    D --> F[Saved code and diff]
    F --> G[Hidden tests and convention check]
    E --> H[Run evidence]
    G --> H
    H --> I[Simple scorecard]
    I --> J[Compare context conditions per model]
    J --> K[Compare observations across models]
```

1. Run excluded pilots, refine Lean on A only, select B, and freeze the inputs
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
6. Compare None with Lean within A, then repeat within B. Compare Accumulated
   with Lean within each model to see the cost of the added guidance.

A model difference alone is not evidence that context failed to transfer. If a
model follows the convention even without context, Lean has no improvement to
demonstrate on that model. Matching or inconclusive results are valid outcomes.

Three repetitions support small, descriptive comparisons, not statistical
significance or universal conclusions. Accumulated bundles length, staleness,
conflicts, and workflow requirements; it cannot isolate their individual effects.
The study does not test other runtimes, skills, memories, or artifact handoffs.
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

| Task | Run ID | Model | Context | Task passed? | Convention followed? | Time | Tokens / tools | Stale-rule detours | Conflict choice |
|---|---|---|---|---|---|---|---|---|---|
| T1: Duplicate services | | | | | Not applicable | | | | |
| T2: Deployment mode | | | | | | | | | |

#### Aggregate results

Add one row per task, model, and context: 12 rows in total. Show counts out of
three for task success and T2 convention-following, and medians for effort and
detours. A median is the middle of the three measurements; retain all run values
in the supporting data.

| Task | Model | Context | Task passes | Convention followed | Median time | Median tokens | Median tools | Median stale-rule detours |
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
preflight and excluded source-model pilots. The ledger/report reorganization
changes configuration paths, so current launch attestation must be refreshed
before freeze or another model call. Both models use the same shell-only profile
with OS-contained candidate grading.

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
passed, B was selected, and excluded A-only Lean pilots passed both tasks and
the T2 convention check. These pilots do not establish an effect of context or
transfer to B. The final freeze and 36 scored runs remain step 5 work.

| Check | Current evidence |
|---|---|
| Machinery | 33 tests passed after reorganization; 1,797 exported hashes and 89 documentation links verified |
| A-only T1 Lean pilot | 30/30 functional checks; 6/6 regression checks |
| A-only T2 Lean pilot | 49/49 functional checks; 5/5 regressions; 11/11 convention checks |
| Context revision | Lean retained unchanged; exact prefix preserved in Accumulated |
| Next gate | Refresh location-bound preflight, then review freeze and scored-run approval |

- [Execution plan and validation log](reports/execution-plan.md): steps 1-4 and remaining work.
- [Step 4 completion](reports/step-4-completion.md): verified preflight, pilot inventory, and decisions.
- [Results template](reports/experiment-template.md): tables to populate after execution.
- [Article bridge](reports/article-bridge.md): series background and publication notes,
  kept separate from the experiment definition.
