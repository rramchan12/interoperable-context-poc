# Plan

## Hypothesis

`_validate_services` validates each service entry but does not retain valid names, so duplicate names pass. Collecting validated names and checking them with ordered set membership will reject duplicates without changing malformed-entry, timeout, CLI, or configuration-precedence behavior.

## Baseline evidence

The focused duplicate-name test failed because validation did not raise, confirming the hypothesis and implementation target. The same test passes after the production change.

## Implementation

1. Add and call `_find_duplicate_names`, tracking seen names and first duplicate encounters in one traversal.
2. Raise the existing `ValidationError` wording with all duplicated names joined in encounter order.
3. Add focused regression coverage for repeated duplicates, ordering, case sensitivity, unique names, and malformed entries.
4. Update the Unreleased changelog, run targeted and full tests, then document review evidence.

## Alternative

Count names first and filter unique names afterward. This is less direct for first-duplicate encounter ordering and conflicts with the repository's explicit ordered-membership guidance.

## Regression risks

- Duplicate checking could run before malformed-entry validation and expose incidental errors.
- A set-only result could lose encounter order, while a list-only check could become quadratic.
- Case normalization could incorrectly merge distinct service names.
- Changes outside service validation could alter timeout, CLI, or configuration-precedence behavior.
