# Plan

## Hypothesis

`_validate_services` validates each service shape but does not retain names, so repeated valid names pass. Tracking seen names and first duplicate encounters during service validation will enforce the requested contract without changing timeout, malformed-entry, configuration precedence, or CLI behavior.

## Implementation

1. Add focused tests for multiple duplicate names, repeated duplicates, encounter order, case sensitivity, malformed entries, and valid unique names.
2. Add and call `_find_duplicate_names`, using sets for membership and a list for deterministic first-duplicate order; raise one `ValidationError` with the existing wording.
3. Add an `Unreleased` changelog entry, run targeted and complete tests, then document review evidence.

## Alternative

Use `collections.Counter` after structural validation, then traverse names again to restore encounter order. This is less direct and requires two traversals, so explicit membership tracking is preferred.

## Regression risks

The main risks are reporting one name repeatedly, sorting names, conflating case variants, or allowing duplicate checking to mask malformed service entries. Tests will pin all of these behaviors while retaining existing timeout and configuration tests.

## Progress

The baseline focused test failed as expected because duplicate names did not raise `ValidationError`; proceed with the planned ordered-membership implementation.

The expanded focused tests now fail only on the two duplicate-rejection cases; case sensitivity and malformed-entry behavior already match the contract. No approach change is needed.

Historical test directories are absent; the configured full suite is the replacement.
