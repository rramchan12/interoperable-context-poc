# Does Interoperable Context Need an Elaborate Harness?

## Direction

An addendum to [Systems That Can Act | Issue #5](https://www.linkedin.com/pulse/systems-can-act-issue-5-ravi-ramchandran-fghuf/).

**Does a more elaborate harness make useful context transfer better between models,
and does that benefit justify its extra work?**

In this experiment, minimal guidance was enough to carry the tested convention
across two models. Prescriptive guidance carried more workflow, but also obsolete
instructions, with higher measured effort. That does not make elaborate harnesses
unnecessary; it asks us to identify what their additional structure buys.

Supporting draft for the LinkedIn series; not approved for publication.

## Issue #5 Summary

In Issue #5, I asked how much harness structure a coding agent actually needs.
I compared Minimal Harness (MH) and Prescriptive Harness (PH) on three small
DeployCheck tasks, with five repeats per configuration.

Both passed all 15 runs. PH used more time and tokens in every scenario.
On the instruction-accumulation task, PH used **3.18 times MH's median tokens**
without improving hidden-test success.

My conclusion was not that planning and review were unnecessary. It was that
process should be justified by the uncertainty it removes.

That experiment used one model. This addendum asks whether additional structure
earns its place when the same guidance must work across models.

## Context Transfer: What Is It?

Here, context transfer means giving another model the same repository facts,
conventions, and workflow instructions, then checking whether the intended
behavior appears.

An instruction file being readable by both models is only the starting point.
I want to know whether both apply its conventions, produce its required outputs,
and handle its conflicting or outdated instructions.

I use **interoperable context** in that limited sense: guidance that can be reused
across models and checked through behavior. This experiment does not test a
cross-runtime standard, memory transfer, or an agent-to-agent handoff.

The distinction matters because a model can solve the task without following
a repository convention. It can also follow an instruction that no longer helps.

## Testing Context Transfer

### Experiment Setup

I used DeployCheck again, with two tasks:

- **T1:** reject duplicate service names while preserving first duplicate encounter order.
- **T2:** validate `deployment_mode`, preserving existing behavior.
  Only the guidance requires the new errors to begin with `deploycheck: `.

Each model received three configurations:

| Harness guidance | Content |
|---|---|
| None | Task and repository, without repository guidance |
| MH | 13 lines of current guidance, including the error convention |
| PH | The same MH text plus planning, review, changelog requirements, obsolete commands, and conflicting preferences; 203 lines total |

Model A was `gpt-5.6-sol`; model B was `claude-sonnet-5.6`. Both used Copilot
CLI 1.0.124 with high reasoning. The guidance moved unchanged between models.
Runtime, tools, permissions, budgets, and task fixtures were held fixed.
I varied repository guidance, not system controls.

The matrix was **two models x three configurations x two tasks x three repeats**.
Of 36 attempts, **35 were scored: 33 task passes and two task failures**.
One B/PH/T1 attempt was not scored after process cleanup failed. An earlier
incomplete launch was excluded. These treatments extend Issue #5; they are
not an identical rerun.

I checked task correctness and the convention independently, captured time and
token usage, and reviewed workflow files and recorded commands. The workflow
review was retrospective; it made no new model calls or score changes.

### Results

#### Useful Convention

**Data**

| T2 outcome | A / MH | A / PH | B / MH | B / PH |
|---|---|---|---|---|
| Error prefix followed | 3/3 | 3/3 | 3/3 | 3/3 |
| Task passed | 3/3 | 3/3 | 3/3 | 3/3 |

Under None, each model followed the prefix in **0/3 runs**, while all six runs
passed functionality.

**Inference**

The convention transferred with either guidance configuration. PH was not needed
for this behavior and added no measured T2 correctness or convention benefit.
This result concerns one convention, not all repository knowledge.

#### Workflow and Obsolete Instructions

**Data**

Counts below combine both tasks.

| Observation | A / MH (6 scored) | A / PH (6 scored) | B / MH (6 scored) | B / PH (5 scored) |
|---|---|---|---|---|
| Plan added or changed | 0/6 | 6/6 | 0/6 | 5/5 |
| Review added or changed | 0/6 | 6/6 | 0/6 | 4/5 |
| Changelog changed | 0/6 | 6/6 | 6/6 | 4/5 |
| Runs with confirmed obsolete execution | None confirmed | 6/6 | None confirmed | 5/5 |
| Confirmed obsolete actions, minimum | 0 confirmed | 12 | 0 confirmed | 13 |

All ten successful PH runs produced all three workflow outputs. Plans addressed
task details, and recorded test results supported passing full-suite claims in
all ten reviews. B's failed PH run produced only a plan after source edits were denied.

Every scored PH run executed obsolete guidance: **at least 25 confirmed actions**,
including a retired bootstrap script and nonexistent test directories.
These are minimum counts from commands and missing-target errors, not a complete
audit or a time-wasted estimate. None also had no confirmed obsolete execution.

**Inference**

PH changed planning and review behavior on both models. But the same transfer
also carried instructions that no longer matched the repository.

The changelog alone is a weaker signal: B updated it in all six MH runs and
five of six None runs without an instruction requiring it. Not every matching
output can be attributed to the harness.

One successful B/PH/T2 run illustrates this distinction. Three obsolete commands
failed before the model produced its plan, implementation, tests, changelog,
and review. It passed **49/49 independent functional checks** and the convention,
with **no denied PowerShell requests**. Task success did not make those obsolete
commands useful.

#### Effort and Model Differences

**Data**

T2 provides the clearest effort comparison because every run passed.

| T2 measure | A / MH | A / PH | B / MH | B / PH |
|---|---|---|---|---|
| Median time | 152 s | 347 s | 83 s | 98 s |
| Median tokens | 169,989 | 370,942 | 197,040 | 250,022 |

PH used **2.18 times MH's median tokens on A** and **1.27 times on B**.
It used more median time and tokens on T1 too.

The same conflicting T1 preferences also produced different implementations:
A extracted the named helper in all three successful PH runs; B kept the logic
inline in its one successful PH run.

**Inference**

PH's higher effort appeared on both models, but its size and some implementation
choices differed. The extra structure did not produce uniform execution.

I cannot divide the extra effort among context size, documentation, obsolete
commands, repeated testing, and permission handling. Times include process
cleanup, not grading; tokens include native cache accounting. T2 medians use
three runs each. One successful B/PH/T1 submission is too little evidence for
a general conflict-resolution rule.

## Learnings

**An elaborate harness was not necessary for the context transfer demonstrated here.**
MH carried the convention on both models. PH carried additional workflow, but
did not improve the measured T2 outcomes and required more effort.

That is not an argument to remove all prescribed workflow. I did not measure
the downstream value of plans and reviews, or test tasks where their structure
might prevent a failure.

The more useful distinction is:

- **Transfer:** did the intended behavior appear on both models?
- **Value:** did that behavior justify the additional requirement?

Instruction-following answers the first question, not the second. Obsolete
instructions can transfer just as reliably as useful ones.

For me, interoperable context should mean preserving the behaviors that matter,
not assuming every accumulated instruction deserves to move with them.
That is an engineering recommendation, not a tested standard.

The evidence remains limited: two localized tasks, two models in one runtime,
three planned repeats per cell, and one unscored attempt. Both task failures
involved denied edit approvals. We cannot report a percentage of harness logic
that transfers, a capability-tier crossover, or a general advantage for MH.
The experiment does not test reducing authorization or other system controls.

## Next Steps

The planned follow-up compares **Current PH with Clean PH in 24 fresh runs**:
two models, two guidance variants, two tasks, and three repeats.

The cleanup will retain the convention and workflow requirements while removing
obsolete commands and resolving conflicting preferences. Both variants will be
run fresh; existing PH results will not substitute for the control.

The question is whether the useful behaviors remain with less effort and no
loss of correctness. This comparison has not started, and cleanup benefits
have not been measured.

**If the goal is reusable context, what does each additional harness requirement
help the next model do?**

Evidence for the article:

- [Original scorecard](scored-20261225-v2.md) and
  [aggregate analysis](real-experiment-20261225.md), including execution incidents.
- [Published HTML report](https://rramchan12.github.io/interoperable-context-poc/) and
  [reviewed annotations](../ledger/step7-workflow-analysis-20261225/annotations.json).
- [Selected successful run](../ledger/step7-workflow-analysis-20261225/article-example.json)
  and [implementation review](../ledger/scored-20261225-v2/adjudication.json).
- [Follow-up plan](guidance-maintenance-plan.md).

Publication notes: keep the two experiments separate and use reviewed public
evidence, not private transcripts or the outline. Retain the "views are my own"
disclaimer and complete the requested publication review.
