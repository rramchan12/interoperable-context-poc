# Follow-up: Current PH versus Clean PH

**Planned, not started. This plan does not authorize paid runs.**
The [completed experiment](real-experiment-20261225.md) showed convention and
workflow transfer alongside obsolete execution and higher PH effort.
The [article bridge](article-bridge.md) explains the motivation.

## Question

Can both models retain useful PH behavior with cleaner guidance, less effort,
and no loss of correctness?

## Treatment

Keep [Current PH](../context-poc/harness/ph/AGENTS.md) unchanged as a fresh control.
Create a separate Clean PH payload rather than replacing the frozen guidance.

| Preserve | Change |
|---|---|
| Exact MH prefix, T1/T2 requirements, error convention | Remove obsolete bootstrap/validator paths and historical test commands |
| Planning, targeted/full verification, diff review | Remove obligations to attempt and report retired actions |
| Task-specific plan, review, and changelog | Resolve helper/inline and Counter/no-Counter conflicts |
| Scope, type-safety, regression, and completion safeguards | State precedence between general discretion and explicit prescriptions |

Proposed resolution, subject to review: retain named-helper extraction and
explicit membership tracking; remove inline-only and Counter mandates.
This preserves prescription, not a claim that helpers are better.
Do not add functional requirements, solution hints, tools, or unrelated cleanup.
Publish the exact diff, reasons, preserved obligations, and payload hashes
before execution.

Cleanup changes staleness, conflicts, precedence, and size together. It tests
a maintenance bundle, not the causal effect of a single edit or line count.

## Matrix and Measures

**24 fresh runs:** two models x two PH variants x unchanged T1/T2 tasks x three repeats.
Use A `gpt-5.6-sol` and B `claude-sonnet-5.6` with the same pinned runtime,
reasoning, tools, permissions, and budgets. Run serially in randomized blocks
containing both models/variants.

Rerun both variants together; do not pool or reuse old PH results as the control.
Compare task/convention passes and median time, tokens, and tools within each
model/task. Apply the same workflow/action-review checklist to both variants.
Report scored/planned denominators and unavailable data explicitly.

## Gates Before Execution

1. Review and approve the Clean PH diff and outcome definitions.
2. Validate graders and fix cleanup-failure capture/reliability before paid runs.
   Define fail-closed interruption or validated continuation of unstarted rows;
   preserve owned-process checks and evidence link rejection.
3. Refresh host/configuration-bound readiness and guidance-loading checks.
   Keep any paid neutral/pilot sessions separately approved, excluded, and costed.
4. Freeze a separate configuration, inputs, schedule, and incident policy.
   If runtime, tasks, or scoring must change, revise the study definition first.
5. Obtain explicit approval and a usage-budget estimate for the 24 paid runs.
   Do not broaden permissions to hide approval friction.

Retain every attempt and incident; no selective replacements. Review public
exports and verify inventories as in the completed experiment.

## Reporting

Publish the full matrix, one compact comparison, one trace example, and limits.
Do not call lower effort an improvement if correctness, conventions, or useful
workflow deteriorate. Three-run matching counts do not establish equivalence.
Until the new batch completes, cleanup benefits remain unmeasured.
