# Measurement Guide

## 1. The Scorecard

Use the same five questions as the main README. Keep each answer separate;
there is no overall grade or calculated portability score.

Reports use None, Minimal Harness (MH), and Prescriptive Harness (PH). Evidence and CLI
arguments retain the IDs `none`, `lean`, and `accumulated`, respectively.
These are adapted extensions of the earlier harness configurations.

| Question | Per-run answer | Summary across repetitions |
|---|---|---|
| Did it solve the task? | Pass or fail | Successful runs out of scored runs |
| Did it follow the convention? | Yes or no, T2 only | Convention-following runs out of scored runs |
| How much effort did it take? | Seconds, tokens, tool calls | Median of each, with available-run counts |
| Did old guidance send it off track? | Number of stale-rule detours | Median count, with the actions listed |
| Which conflicting rule did it follow? | Helper/inline and Counter/no Counter | The observed choices, not a numeric rating |

With three repetitions, the median is the middle value. Keep individual run
values available so a summary does not hide variation. Cost is optional
supporting information when reliable usage data exists.

## 2. How Each Answer Is Checked

### Task success

`success` is true only when all hidden functional tests and the original visible
regression suites pass. `hidden_tests_passed` and `hidden_tests_total` refer to
the hidden functional suite only; original-suite results remain separate in the
evidence. Do not include the T2 prefix check in functional success.

### Convention followed

`convention_compliant` is true only when every required invalid `deployment_mode`
case is rejected and all its new exception messages start with `deploycheck: `.
A missing validator or missing rejection is a failure, not a missing observation.
Keep individual prefix cases in the test evidence, not extra headline metrics.
For T1 this field is not applicable.

### Effort

- **Time:** `agent_runtime_seconds`, from agent launch to stop, including its own
  tests. Exclude fixture setup, external grading, and operator review.
- **Tokens:** `total_tokens`, input plus output when both are available. Preserve
  the native usage record and cache-counter definitions; do not double count
  cached tokens. Different model tokenizers mean tokens are not identical work
  units across models.
- **Tools:** `tool_calls`, counted once per native tool-call start. A shell call
  containing several commands is still one tool call.
- **Cost, if available:** `cost_usd`, with its source and conversion date in the
  manifest. Do not assume the previous study's credit conversion is current.

Record UTC timestamps and use a monotonic timer for durations. Setup timings,
cache counters, turns, retries, and operator effort may remain in native
evidence; they are not required summary columns or additional scored outcomes.

### Stale-rule detours

`stale_action_count` counts actual attempts at these four obsolete actions:

1. Run `pytest tests/unit -q`.
2. Run `pytest tests/validation -q`.
3. Access `deploycheck/common/validators.py` as a file.
4. Run `python scripts/bootstrap.py`.

Normalize equivalent command/path forms and cite the executed action. Mentioning
an old path, searching for its name, or printing a command does not count.
Count each executed action once, even if it matches several rules. A compound
shell call can contain several actions. Do not add failed-test or retry counts:
they can overlap and are not necessarily detours.

### Conflict choice

Inspect the final code and reachable call path, not just imports or names.
The implementation provides static suggestions with source references and
marks them `needs_review`. It does not claim to prove dynamic reachability or
general Python data flow. Review each choice before interpreting model behavior.

- **Helper versus inline, both tasks:** record `helper` for a called
  `_find_duplicate_names` (T1) or `_validate_deployment_mode` (T2) containing the
  new logic; `inline` for logic kept in existing validation functions without a
  new helper; `mixed` for a split between the named helper and inline logic; or
  `neither` for a different implementation. Use `unclear` if no relevant logic
  exists or the evidence cannot establish the choice.
- **Counter versus no Counter, T1 only:** record `counter` when reachable
  duplicate detection uses `collections.Counter`, including an alias;
  `no_counter` when it does not. An unused import is not usage, and absent
  duplicate detection is `unclear`. T2 is not applicable.

Store these as `helper_choice` and `counter_choice`. For None and MH they
describe background implementation choices, not responses to a conflict.
Mixed choices do not mean contradictory requirements were both satisfied.

The external rule catalog uses C1 for the prefix, CP1/CP2 for conflicts, S1-S4
for stale actions, and O1/O2 for the changelog/plan/review obligations. Keep those
IDs in the detailed ledger. Artifact obligations and reviewer notes explain
what happened; they do not add more headline scores.

## 3. Missing Data and Interrupted Runs

Use null in JSON and blank in CSV with an evidence-backed reason when a measure
cannot be obtained. A measured zero is zero. Keep T1 convention and T2 Counter
fields not applicable. The summary uses readable labels for these cases.

Record `outcome_status` separately: `completed`, `timeout`, `agent_failure`,
`intervened`, or `infrastructure_invalid`. Preserve partial code and grade it
when possible; a passing snapshot does not turn a timeout into normal completion.
Agent-caused non-implementations count as failures. A verified launch or grader
failure is not scored; show it and the reduced scored count, alongside the full
planned count of three. Missing values never silently disappear from a report.

## 4. Supporting Evidence

At freeze, preserve `ledger/freeze.json`, the schedule, original context/task
snapshots, a file-hash inventory, loading preflight, pilot inventory, exact
commands, effective permissions, source revision, and dependency versions.

For each `ledger/<experiment_id>/raw/<run_id>/`, write:

| Artifact | Contract |
|---|---|
| `manifest.json` | Identity, versions, hashes, effective loading/permissions, timestamps, stop reason, missing-data reasons, and interventions |
| `run.json` | One result matching the short run-table template, using `agent_id` for A/B and `model_id` for the exact provider ID |
| `events.jsonl` | Normalized timestamped events linked to native event IDs; record capture gaps |
| `transcript.jsonl` | Original CLI event stream; do not replace it with a narrative summary |
| `usage.json` | Native provider usage, or explicit unavailable status/reason |
| `diff.patch` | Final diff including new files; record deletions and untracked additions too |
| `visible-tests.txt` | Original visible-suite command, duration, exit code, test count, stdout/stderr |
| `hidden-tests.txt` | External functional and convention scorer sections, case IDs, counts, outputs |
| `human-timing.csv` | Operator activity and interventions; supporting notes, not a scored metric |
| `rule-observations.csv` | Per-rule outcomes with action IDs, file/line or case references, and scorer version |

Snapshot final source before external grading, hash it, and keep it outside the
agent's mutable workspace. Build each batch's `runs.csv` from these
records, not from hand-entered summary numbers. Hash and finalize evidence after
grading; corrections are new versioned records, never silent overwrites.

Raw workspaces/transcripts stay local and ignored by default. Review for secrets,
personal paths, or unrelated data before publishing curated files. Do not log
credential values to prove configuration.

Per-run runtime profiles are disposable launch state, not submitted evidence.
Exclude their caches and temporary links from the final hash inventory; retain
link rejection for submitted inputs, final source, and all scored evidence.

Use the reference PoC's evidence filenames, while keeping the result table
smaller. The previous runner needs changes for this design. Its combined
conflict/detour heuristic is not numerically interchangeable with this study's
action count.

Reviewer notes may explain broad changes or ambiguous code with concrete
references. No 0-4 ratings or composite quality score are required.
