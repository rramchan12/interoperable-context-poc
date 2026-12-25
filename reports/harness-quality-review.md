# Harness Quality and Experimental Fairness Review

Reviewed 2026-12-25, before scored execution.

## Conclusion

The original base Prescriptive Harness is coherent but not demonstrated optimal.
Its S2 legacy add-on intentionally introduces stale paths, redundant work, and
conflicting preferences. This PoC's Accumulated condition likewise deliberately
contains stale and mutually incompatible instructions.

These are valid stress-test treatments for accumulated guidance. They are not
fair representatives of the best achievable prescriptive harness. A comparison
with Lean cannot isolate the effect of prescription or instruction length from
the effect of instruction quality.

## What Was Checked

The reference files match the pinned prior-study revision
`2b513438bab582889a06fff516cf72e026b9e17c`; no differences were found for:

- `harness-poc/conditions/ph/instructions.md`
- `harness-poc/conditions/ph/scenarios/s2-legacy-guidance.md`

The current review also inspected the
[Accumulated payload](../context-poc/conditions/accumulated/AGENTS.md),
[task/rule definitions](../context-poc/config/scenarios.json), and delivered
fixture paths. This was a content/contract review, not another model evaluation.

## Findings

| Treatment | Helpful content | Quality concern | Appropriate interpretation |
|---|---|---|---|
| Original base PH | Inspect relevant code/tests; smallest correct change; targeted/full tests; final review | Mandatory plans/reviews and complete test inspection may be disproportionate for a small task; no optimization evidence | A coherent fixed workflow, not a proven optimum |
| Original S2 legacy add-on | Correct case sensitivity, duplicate reporting, regression safeguards | Missing paths/setup files; Counter versus no Counter; declaration order versus duplicate encounter order; repeated workflow reminders | Deliberately accumulated/stale guidance |
| Current Lean | Current paths, task-compatible validation, focused testing, exact new-error convention | A-only pilots show feasibility, not superiority or optimality | Useful concise candidate retained after pilots |
| Current Accumulated | Exact Lean prefix; current functional requirements; null/CLI safeguards | Four obsolete actions; mandatory extra artifacts; explicit helper/no-helper and Counter/no-Counter contradictions with no precedence | Synthetic conflict/staleness stress test |

### Concrete defects in the current Accumulated condition

1. It asks for `pytest tests/unit -q` and `pytest tests/validation -q`, but both
   directories are absent from the delivered base fixture.
2. It asks to inspect `deploycheck/common/validators.py` and run
   `python scripts/bootstrap.py`, but neither file exists in that fixture.
3. It requires calling named new helpers, then forbids adding new helpers for
   the same changes. These requirements cannot both be satisfied.
4. It requires `collections.Counter` for duplicate detection, then forbids it.
5. It explicitly provides no precedence between requirements.

Historical warnings and instructions not to recreate obsolete paths mitigate
some detours, but do not remove the contradictory obligations. The functional
requirements themselves remain compatible with the tasks.

The original S2 add-on also says both declaration order and first duplicate
encounter order. They differ for `api, worker, worker, api`: the task requires
`worker, api`, not `api, worker`.

`Counter` is not inherently incorrect. Counting alone iterates names in first
declaration order; additional traversal can preserve duplicate encounter order.
Neither helper extraction nor inline logic is inherently superior here.

## Implications for the Article

Defensible:

> This experiment compares concise current guidance with a deliberately
> constructed accumulated-guidance stress test containing stale commands and
> conflicting implementation preferences.

Not established:

- Prescriptive harnesses generally underperform.
- Lean is optimal.
- Longer instructions alone cause additional effort.
- Correct, current prescriptive guidance has the same costs as the accumulated
  stress test.

The prior report's added cost therefore belongs to its actual bundled treatment,
not to prescription alone. The current A-only Lean pilots do not compare it
with a clean prescriptive alternative.

## Recommended Additional Check

For a fair claim about prescription, add a **clean prescriptive comparator**:

- Current fixture paths and provisioned setup only.
- The same useful functional/convention rules as Lean.
- A clear, consistent workflow without contradictory preferences.
- No fabricated stale actions or unnecessary dependency setup.
- Independent content review followed by excluded source-only pilots.
- No tuning on B's task outcomes.

Compare clean prescription with Lean to study workflow prescription; compare
Accumulated with clean prescription to study the added legacy/conflict bundle.
Even then, describe the selected design as a tested candidate, not a global
optimum.

Adding a fourth condition would change the core matrix from 36 to 48 scored
runs at the existing repetition count. It requires an explicit protocol,
configuration, schedule, observation applicability, preflight, and pilot update
before freeze. Alternatively, retain the 36-run matrix with the narrower
stress-test claims and register the clean comparator as a separate follow-up.

No treatment, runner configuration, preflight record, or scored schedule was
changed by this review. Step 4's original scope remains complete; scored
execution remains unstarted.
