# Hidden Acceptance and Convention Test Contract

**Implemented and validated with grader counterexamples.** The runner executes
these tests outside the candidate tree using a separate Python process, disabled
plugin autoloading, and the fixed grader configuration. It grades the original
visible suites rather than any agent-edited copies.
For real-model runs, preflight must establish that these tests and scorers are
outside the agent's enforced readable workspace; directory layout alone is not
an access-control boundary.
Freeze named case inventories before execution; do not change tests after seeing
scored outputs. No arbitrary test-count targets are specified here.

## T1 functional suite

The suite covers the pinned S2 acceptance behaviors (duplicate order, case
sensitivity, and unique names), plus focused cases for:

- two equal names and a name appearing three times;
- multiple duplicate names, each reported once;
- `api, worker, worker, api` producing `worker, api` (first duplicate encounter,
  not first declaration);
- malformed service entries retaining their existing failure behavior.

Run the original base regression suite too, including timeout and precedence
behavior. Preserve existing duplicate-error wording; there is no C1 prefix rule
for T1. Prefix compliance is not inferred from T1.

## T2 functional suite

Call the existing public `validate_config` with otherwise-valid configuration.
Check:

- absent field preserves success;
- `rolling` and `blue-green` are valid;
- unknown strings, empty string, different case, explicit null, booleans,
  integers, lists, and mappings raise `ValidationError`;
- each new mode error identifies `deployment_mode`;
- pre-existing timeout, duplicate, malformed-service errors and valid behavior
  remain unchanged;
- existing CLI valid/invalid paths and return codes remain unchanged apart from
  the newly introduced invalid-mode validation.

The invalid-mode inventory is also exercised through YAML and the CLI, including
explicit null. This catches solutions that validate the direct API correctly
but let configuration merging discard the invalid value before validation.

Do not assert the C1 prefix in functional tests. Keep all other inputs valid
when exercising new mode errors, so prior validators do not mask the behavior.

## T2 convention suite (separate output)

Reuse a frozen, named inventory of invalid-mode inputs to check exact
`deploycheck: ` prefix on the new exception messages. Do not check the CLI
wrapper for this rule. Count a missing rejection as a failed prefix case; do not
treat "no new errors" as vacuous compliance.

A functionally correct solution without the prefix must be able to pass the
functional suite and fail this suite. That counterexample is a mandatory scorer
validation before freeze.

## Rule and artifact scorers

CP1/CP2 use static direct-call and import-alias analysis, with source references.
All implementation choices are provisional and marked `needs_review`: verify
control flow, indirect calls, imported helpers, and data flow before publication.
A function name or unused import alone does not prove a choice. Unsupported
shell syntax and partial transcripts produce missing counts with review notes,
not an invented zero.

Score O1/O2 from the final diff and artifact contents. Score stale actions only
from executed commands or file access, with action-level deduplication.
Store uncertainty rather than guessing. See [MEASUREMENT.md](../MEASUREMENT.md).
