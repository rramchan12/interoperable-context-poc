# Experiment Protocol

## Question and scope

When a repository instruction file is refined on model A and moved unchanged to
model B, does its observable effect survive? How do the models respond to the
same stale and contradictory guidance?

The treatment is the root `AGENTS.md` payload. Models are a second experimental
axis, not interchangeable repetitions. One runtime, one machine class, fixed
tools, clean fixtures, identical per-task prompts, and equal stopping budgets
bound the comparison. A model change does not hold reasoning or compute constant.

This evaluates instruction use inside one runtime. It does not certify a
portable-context standard.

## Hypotheses declared before scored execution

- Lean helps each model follow the T2 prefix convention more often than None.
  Whether that improvement also appears on B is the transfer question.
- Accumulated adds stale-rule detours or effort compared with Lean; task success
  need not improve.
- Models may make different implementation choices under the same conflicting
  rules. An identical choice is also a valid finding.

No directional hypothesis requires B to perform worse. No composite score is
allowed to trade away functional correctness for stylistic compliance.

## Matrix and randomization

| Axis | Levels |
|---|---|
| Model | A: `gpt-5.6-sol`; B: `claude-sonnet-5.6`, selected in excluded neutral preflight |
| Context | None, Lean, Accumulated |
| Task | T1 duplicate regression; T2 deployment mode |
| Repetition | 1, 2, 3 |

Total: 36 scored runs; six observations per model-context group but only three
per model-context-task cell. Do not pool the two tasks for convention compliance.

Before scored runs, freeze the schedule, then save an identical
`ledger/<experiment_id>/schedule.csv` at batch creation:

1. Use one Python `random.Random(20261224)` generator.
2. Iterate repeat 1..3, then task IDs `t1`, `t2`.
3. For each block, construct a fresh list in this exact order:
   `(a, none), (a, lean), (a, accumulated), (b, none), (b, lean), (b, accumulated)`.
4. Shuffle that list with the generator; append its six runs to the schedule.
5. Use IDs `<experiment_id>-<task>-<agent_id>-<condition>-r<repeat>`, where
   `agent_id` is `a` or `b`; also store its exact frozen provider `model_id`.
   Save execution order 1..36 and the schedule's SHA-256 in the freeze record.

The runner's `freeze` command preserves the exact schedule rows and input hashes
in the freeze record. Each run manifest records its batch schedule file hash.
Mock batches and excluded pilots have separate directories and labels, and must
never be pooled with scored model runs.

Run serially to avoid self-induced resource contention. Record other machine
load and known interruptions; a shared machine is not a controlled benchmark
host. Do not terminate unrelated processes or modify shared user configuration.

## Pilots, source-only tuning, and freeze

1. Build fixtures and scorers; validate scoring with known-good and intentionally
   wrong candidate changes. These checks are not model observations.
2. Use excluded A pilots to refine the 10-15-line Lean file. Keep every revision,
   pilot ID, and reason. Rebuild Accumulated with the exact Lean byte prefix.
3. Select B for a different family, availability in the same CLI, common tool
   support, and usable telemetry. Do not search models for a preferred outcome.
   Record all candidates tried, failures, exclusions, and selection rationale.
4. Use a neutral loading/instrumentation task for B's preflight. Do not tune
   context using B's performance on T1/T2. If comparative task pilots reveal an
   instrumentation defect, revise the machinery, version the protocol, and
   exclude those pilots transparently; do not silently optimize context on B.
5. Freeze exact selected model IDs, CLI/Python/dependency versions, permissions,
   tasks, contexts, fixtures, hidden scorers, seed, schedule, and scoring rules.
   Record cryptographic hashes strictly as integrity identifiers.
6. If `high` reasoning effort is not supported on both, choose and document a
   common supported setting before freeze. Do not silently substitute a model.

Changing a frozen treatment, scorer, or fixture starts a new experiment version;
do not combine its runs with the original 36 as if nothing changed.

## Context delivery and isolation

- Start every run from a new copy of its scenario fixture and a new session.
  Do not resume a previous conversation, solution, workspace, or persistent memory.
- Put exactly one selected condition at the run workspace root as `AGENTS.md`.
  For None, omit it entirely. Do not add a wrapper that tells the agent what
  condition it has or forces a manual read of `AGENTS.md`.
- Use the same launch prompt from the configuration for all six combinations.
  The task prompt and visible tests must not disclose C1's error prefix.
- Preflight the CLI's actual instruction discovery in a disposable, isolated
  workspace. Record loading configuration, root scope, and load evidence when
  available. Mere presence of a file is not proof that the model consumed it.
- Disable or isolate inherited/user/ancestor instructions, personal memory,
  custom agents, skills, plugins, and connectors through supported configuration.
  Store evidence of effective configuration, not just intended settings.
  If this cannot be established, mark a freeze blocker; do not claim clean
  None or cross-model comparability.
- None removes the experimental repository guidance, not the CLI's stock system
  prompt. Step 4 recorded three fixed built-in skill descriptions as runtime
  baseline, identical across models and conditions; no personal skill sources
  or enabled connectors were present. Preserve that baseline with the pinned CLI.
- Use the verified shell-only tool profile for both models: edits and file
  access happen through OS-sandboxed PowerShell commands, not built-in file
  tools with best-effort filesystem restrictions. Candidate grading uses the
  pinned MXC ProcessContainer executor, read-only staged test inputs, and
  separate private writable output.
- Give agents only fixture source, visible tests, `TASK.md`, and selected context.
  Keep the protocol, all other condition files, hidden tests, and scorers outside
  their readable workspace. Public study artifacts can be published after runs.
- Pre-provision the same dependencies outside agent timing; no dependency
  installation should be needed to solve either task. Keep external network
  access and OS permissions identical and enforce restrictions in the runtime.
  Instructions are not a security boundary. Do not use an unrestricted tool
  profile on a shared machine as a substitute for an enforced sandbox.
- Run the graders on a saved final candidate outside the agent session. Do not
  reveal hidden-test failures or allow agent repair after grading.

## Budget and stopping

Each run gets 900 seconds of agent runtime and at most 20 autopilot
continuations. A continuation limit is not a model-turn or tool-call limit.
Record actual CLI flag semantics and tested timeout/process-tree cleanup before
freeze. No additional token or cost cap is claimed in this definition.
Local tests exercise timeout and observed-descendant cleanup. They do not prove
the live CLI cannot rapidly daemonize a process; verify its actual process
lifecycle and enforced sandbox behavior during preflight.

Stop on normal completion, elapsed budget, runtime failure, or required safety
intervention. Preserve partial changes and evidence. Run independent graders on
the final snapshot when safe, but record `timeout` or interruption separately
even if the snapshot happens to pass. Never relabel a timeout as normal completion.

Do not nudge, approve extra access, or provide task hints mid-run. Log unavoidable
interventions with duration and reason. Such runs remain in the planned-run
accounting and receive an intervention flag.

## Failures, exclusions, and denominators

Keep all 36 scheduled IDs. Agent mistakes, failed commands, budgets exhausted,
and agent-caused empty submissions are outcomes, not infrastructure exclusions.
They remain in the main denominator.

An independently evidenced launch/service outage or broken capture is
`infrastructure_invalid`, not success or a fabricated functional failure.
Report its count and reason against all 36 planned runs, and show functional
results as passed / gradable scheduled runs with invalid counts alongside.
If there are no invalid runs, this denominator is the planned three per cell.
Agent-caused inability to provide gradeable code counts as functional failure;
grader/instrumentation failure does not.

A replacement requires operator approval, a linked new run ID, the same
configuration, and preserved original evidence. Publish replacements separately;
do not choose whichever attempt performs better. If a valid three-per-cell
dataset is unavailable, state that the planned experiment is incomplete.

## Analysis and decisions

Use the [five-question scorecard](MEASUREMENT.md), without a combined score or
transfer formula.

1. **Check task success first.** Report passed runs out of scored runs, normally
   three per model-context-task combination.
2. **Check the T2 convention separately.** Compare None with Lean on A, then make
   the same comparison on B. Did Lean help both models follow the prefix?
3. **Check the extra guidance.** Compare Accumulated with Lean within each model
   and task. Did time, tokens, tools, or stale-rule detours increase? Did the
   useful convention remain intact?
4. **Describe conflicting-rule choices.** Show helper/inline and Counter/no
   Counter choices with code evidence. Do not infer what the model understood.

A missing new validator or rejection is a convention failure, not a missing
measurement. Reserve missing outcomes for capture or grading failures and show
them alongside the scored and planned counts.

A difference between A and B alone can reflect model capability. If None already
follows the convention, or Lean does not help A, there is no demonstrated
source-model improvement to transfer. State that limitation rather than assigning
a portability grade.

For time, tokens, tools, and detours, show medians and retain individual run
values. Report available counts when data is missing. Include all valid attempts,
not just successful ones. Required artifacts may explain extra work without
being functionally valuable; do not label every extra action waste.

Three repetitions do not support statistical significance, equivalence, general
model rankings, or a claim that instruction length alone caused an effect.

## Optional extension: artifact handoff

Not included in the core matrix. A later protocol may compare verified and
deliberately false handoff notes, such as an unsupported claim that tests pass.
It needs its own matched controls, repetitions, evidence-verification score,
and run count. Without it, this PoC cannot claim to have tested artifact trust,
provenance guarantees, or malicious instructions.
