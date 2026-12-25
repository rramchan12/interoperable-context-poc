# Article Bridge: Portable Context Is Not Portable Behavior

This is supporting material for the author's LinkedIn evaluation series, not a
finished article or text to publish automatically.

The [main README](../README.md) stands alone as the experiment definition.
Series continuity, article wording, and publication notes live here rather than
being prerequisites for understanding the experiment.

## Continuity with the evaluation series

The prior question was **how much scaffolding does one model need?**
The next question is **does moving the same guidance preserve its intended
behavior on another model, and does harness guidance help over a task-only
baseline?**
Here, `AGENTS.md` is the repository-guidance layer of the harness, not its full
runtime, tool, and workflow machinery. MH is not the presumed winner.
The limited experiment can illustrate why transferable context needs behavioral
checks: portable instruction bytes alone do not establish portable behavior.
Non-automatic transfer or guidance value must be observed, not written into the
conclusion before the scored runs.
This is an extension of the prior Minimal Harness (MH) and Prescriptive Harness (PH) comparison:
MH keeps current concise guidance; PH carries
forward S2's fixed workflow and historical additions. DeployCheck and T1 provide
continuity, while T2 adds a context-only convention and both models receive the
same adapted payloads. None supplies a baseline. The prior and current treatments
are related, not identical.

Possible transition, grounded in the completed prior study:

> In my harness evaluation, both configurations solved all five duplicate-name
> runs. The accumulated configuration used 3.18 times the median tokens and
> produced a median of six transcript-detected conflicts or detours. That raised
> a different question: if I move the same guidance to another model, do its
> useful conventions and its costs move with it?

Source: [the pinned prior report](https://github.com/rramchan12/harness-effectiveness-poc/blob/2b513438bab582889a06fff516cf72e026b9e17c/reports/real-experiment-20261203.md).
The six is a heuristic combined measure, not six verified distinct conflicts.
The public [harness report](https://rramchan12.github.io/harness-effectiveness-poc/)
can support a series backlink; the prior LinkedIn article URL is still to be
supplied. Do not guess its URL or claim it was verified here.

## Methods paragraph for outline section 5

> I designed a 36-run experiment using two model families inside the same
> GitHub Copilot CLI runtime. Each model receives two DeployCheck tasks under
> three conditions: None, Minimal Harness (MH) guidance checked only on the source model,
> and Prescriptive Harness (PH) guidance extending the earlier S2 treatment.
> Each combination is repeated
> three times in a randomized order. One task repeats the earlier duplicate-name
> change; the other introduces a new validation rule whose error-prefix convention
> exists only in AGENTS.md. I record whether the task passes, whether the convention
> is followed, how much time and usage it takes, which stale actions are attempted,
> and which conflicting implementation preference the final code follows.

This is accurate in the **designed** tense now. Change to **ran** only after
execution, replacing model/version placeholders with frozen facts and stating
any deviations from 36 valid runs.

## A Simple Scorecard for the Article

Use the same five questions as the experiment, rather than introducing a
separate set of article metrics:

1. Did the task pass?
2. Did the new errors follow the context-only convention?
3. How much time, how many tokens, and how many tool calls did it take?
4. How many times did the agent attempt the specified obsolete actions?
5. Did it use a helper or inline logic, and did it use `Counter`?

Report task and convention counts out of scored runs, normally three per
combination. Use median time, tokens, and tools for effort. Keep conflict choices
descriptive. Compare both guidance configurations with None within each model before discussing model
differences; there is no combined portability score.

## Fit to the supplied outline

| Outline section | Evidence or treatment |
|---|---|
| 1: opening | Use the verified earlier S2 observation, or a genuine practitioner incident; do not invent one |
| 2-3: letter and industry views | Public-source fact-check still required; not findings of this PoC |
| 4: research | Verify original papers, metrics, and scope before repeating percentages; not validated by this definition |
| 5: experiment | Use the protocol, matrix, frozen model identities, and separate functional/convention scores |
| 6: results | Populate only from finalized run evidence and the report template |
| 7: guarantees | Present as engineering recommendations, tied to observations where supported |
| 8: limitations | State one runtime, two models, three repetitions, and bundled treatment |
| 9: adoption checklist | Propose portable behavior checks; do not describe an implemented conformance standard |
| 10: closing question | Retain: "If your AGENTS.md moved to another agent tomorrow, how would you know it still worked?" |

## What this experiment can and cannot support

- **Format versus behavior:** shared bytes plus per-model observations can
  illustrate the distinction. Matching outcomes are as legitimate as divergence.
- **Context with its own tests:** T2 demonstrates the design of an independently
  checkable convention. Whether this should become a standard is a recommendation,
  not an experimental finding.
- **Conflict handling:** observable implementation differences can motivate
  explicit precedence; this study does not implement a conflict-detecting standard.
- **Guidance configuration:** PH versus MH measures the whole added bundle.
  It cannot show that line count alone caused any overhead.
- **Rule ownership, reasons, expiry:** useful governance proposals, not tested
  treatments in this matrix.
- **Artifact evidence and trust:** not tested unless the separately registered
  handoff extension is executed.
- **System controls:** runtime enforcement is a prerequisite here, not a variable
  being evaluated. Instruction compliance cannot establish security guarantees.

## Publication guardrails

The [harness quality review](harness-quality-review.md) distinguishes the
coherent base Prescriptive Harness from its deliberately stale/conflicting S2
add-on and the adapted PH treatment. Neither study establishes an
optimal harness or that prescription itself causes overhead. A clean
prescriptive comparator would be needed for that narrower causal comparison.

Keep three layers distinct: what happened in a trace, what was measured across
runs, and what the author recommends. Preserve negative or inconclusive results,
including an already-compliant None baseline or no observed model differences.

Use only public sources in the published article. Verify the letter's date,
signatories, scope, current standardization status, analyst attributions, and
research claims independently; this package has not done that fact-check.
Retain the outline's "views are my own" disclaimer and its requested internal
publication review. Do not publish raw transcripts or the private outline link
without reviewing access, privacy, and publication permissions.
