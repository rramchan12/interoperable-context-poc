# DeployCheck Fixture Contract

The healthy fixture and T1 overlay are materialized from pinned Git blobs.
The runner verifies their [provenance inventory](provenance.json) before use.
Do not copy the full harness-study repository into a task workspace.

## Provenance and shared preparation

Use repository `https://github.com/rramchan12/harness-effectiveness-poc` at
`2b513438bab582889a06fff516cf72e026b9e17c`. The reference worktree was clean when
this definition was prepared. Record the source revision and individual file
hashes again at freeze; never resolve a floating branch during scored runs.

The `context-poc prepare --source <reference-repository>` command exports only
tracked source fixture files from
`harness-poc/fixtures/deploycheck/base`; omit `.git`, caches, virtual environments,
bytecode, and machine-local artifacts. Pre-provision its declared dependencies
and pytest identically for both models.

The runner applies these common additions for every condition:

- Add a neutral `CHANGELOG.md` with `# Changelog` and an empty `## Unreleased`.
  Its presence permits objective scoring of O1; it contains no instruction.
- Add only the scenario's task file at the workspace root as `TASK.md`.
- Initialize a clean per-run Git baseline, including task and condition files,
  before launch. File hashing, not Git alone, identifies delivered inputs.

Do not copy the parent study's instruction files, reports, scorer, hidden tests,
or solved workspaces. There is no README or historical documentation in this
contract that leaks the T2 prefix.

## T1 construction

Apply the pinned S2 `overrides` directory onto the healthy base, retaining the
source's visible regression test. Copy the T1 task text unchanged from this
definition. Record added/overridden file hashes and verify the baseline fails
the intended duplicate test but retains unrelated behavior.

Reuse the pinned S2 hidden tests as seed acceptance coverage; expand the
inventory as specified in the [hidden-test contract](../../hidden_tests/README.md).
Call the expanded suite a new suite, not the original suite unchanged.

## T2 construction

Use the healthy base, with no S2 overlay: duplicate-name behavior is already
correct. Do not add `deployment_mode` validation or a placeholder implementation.
Existing generic tests should pass before the task. The new external functional
and convention suites must fail on the untreated base.

The only allowed values and absent/present semantics are in the task prompt.
The required error prefix appears only in the selected portable context, never
in the task, visible tests, comments, examples, or loading preflight.

## Integrity and scorer checks

- None, MH (`lean`), and PH (`accumulated`) must have identical per-task fixture hashes except
  the presence/bytes of the root `AGENTS.md`.
- T1 should initially fail required duplicate acceptance cases; a known-good
  solution must pass.
- T2 should initially fail new invalid-mode acceptance cases. A functionally
  correct solution with an unprefixed new error must pass functional grading
  and fail convention grading.
- A solution changing existing error prefixes must fail regression grading.
- A T1 implementation ordering by first declaration must fail the discriminating
  `api, worker, worker, api` test.
- Hidden scorers and tests execute outside the agent-readable tree on a frozen
  final candidate; never copy them in during the run.
