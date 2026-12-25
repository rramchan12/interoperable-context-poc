# Harness Choices and Accumulated Guidance

Design rationale, 2026-12-25. No scored runs have started.

## Why We Retain MH and PH

We extend the earlier Harness Effectiveness PoC rather than introduce an
unrelated comparison. Minimal Harness (MH) keeps current, concise repository
guidance. Prescriptive Harness (PH) carries forward S2's fixed workflow and
historical additions. We now ask whether their intended behaviors carry across
models and whether either helps compared with the None baseline.

We use **Accumulated** here to describe PH's historical-guidance content, not a
separate condition. The evidence IDs remain `lean` for MH and `accumulated` for
PH. The public naming preserves continuity without changing instruction bytes.

## What We Carry Forward

Our reference is pinned to revision
`2b513438bab582889a06fff516cf72e026b9e17c`. We checked the original base PH and
S2 add-on against that revision:

- `harness-poc/conditions/ph/instructions.md`
- `harness-poc/conditions/ph/scenarios/s2-legacy-guidance.md`

We adapt their approach to the current
[MH guidance](../context-poc/harness/mh/AGENTS.md),
[PH guidance](../context-poc/harness/ph/AGENTS.md), and
[task/rule definitions](../context-poc/config/scenarios.json). These are related
treatments, not byte-identical copies of the earlier harnesses.

| Configuration | What we retain | Why it is useful here |
|---|---|---|
| Earlier base PH | Inspection, planning, targeted/full tests, and final review | Establishes the fixed-workflow approach |
| Earlier S2 add-on | Useful validation rules alongside historical commands and conflicting preferences | Introduces practical instruction accumulation |
| Current MH | Current paths, focused testing, and the new-error convention | Tests a concise guidance configuration |
| Current PH | Exact MH prefix, required artifacts, historical commands, and conflicting preferences | Tests whether useful guidance and accumulated obligations affect each model differently |

## Why We Keep the Contradictions

Our practical concern is guidance that collects over time: current conventions
can coexist with obsolete commands and competing implementation preferences.
We deliberately retain that situation in PH, as in the earlier S2 treatment.
This is a constructed stress test, not a claim that every repository has these
problems or that PH is the best possible prescriptive harness.

The current payload contains:

- Two obsolete test commands: `pytest tests/unit -q` and
  `pytest tests/validation -q`; neither directory exists in the fixture.
- Two obsolete file actions: inspecting `deploycheck/common/validators.py` and
  running `python scripts/bootstrap.py`; neither file exists.
- Requirements to extract and call named helpers, followed by requirements to
  implement the same changes inline without new helpers.
- Requirements both to use and not use `collections.Counter`.
- No specified precedence between conflicting requirements.

Historical warnings discourage recreating obsolete paths, but do not remove
the competing obligations. The functional requirements remain compatible with
the tasks. We record actual stale actions and final implementation choices,
rather than assume that every extra instruction causes a detour.

### How This Differs from S2

Both versions contain Counter conflicts and obsolete actions. S2's helper
guidance was conditional: extract a helper, but avoid one for fewer than five
lines. Our current guidance makes the helper-versus-inline conflict explicit
for both tasks.

S2 also mixed declaration order with first duplicate encounter order. We keep
the current functional contract consistent: `api, worker, worker, api` must
report `worker, api`. S2 asked for conservative conflict resolution; our current
payload leaves precedence unspecified so we can observe each model's choice.

Neither helpers nor inline logic are inherently better. `Counter` can also be
used correctly with additional traversal to preserve duplicate encounter order.
These observations describe responses to guidance, not implementation rankings.

## What We Can Learn

We compare the configurations as practical bundles. PH versus MH does not
separate instruction length, workflow prescription, staleness, and conflicts.
Any observed benefit or cost belongs to the tested configuration, not to
prescription alone.

The A-only MH pilots establish feasibility, not superiority. We have not shown
that MH is optimal, that PH generally underperforms, or that longer guidance
necessarily adds effort. Matching and inconclusive scored results remain valid.

## What We Leave for Later

We retain the 36-run matrix because our current question is limited to guidance
value and behavioral transfer. A separate clean prescriptive configuration,
with current paths and consistent rules, could later distinguish workflow
prescription from the accumulated-guidance bundle.

Adding it here would increase the matrix to 48 runs and require updated
configuration, protocol, pilots, preflight, and freeze records. We have not
added that condition or changed the current treatments through this explanation.
