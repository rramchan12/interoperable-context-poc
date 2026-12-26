# Plan

## Hypothesis

`_validate_services` validates each service entry but does not retain valid names, so duplicate names pass. Collecting validated names and checking them with ordered set membership will reject duplicates without changing malformed-entry precedence or case sensitivity.

## Implementation

1. Add and call `_find_duplicate_names`, using `seen` and `duplicates_seen` sets plus an ordered result list.
2. Raise `ValidationError` with the existing `duplicate service names: ...` wording after every service entry has passed structural validation.
3. Add focused tests for duplicate de-duplication/order, case sensitivity, valid unique names, and malformed entries.
4. Add the required `Unreleased` changelog entry, run targeted and complete test suites, and document review results.

## Alternative

Duplicate counts could be computed with `collections.Counter`, then names could be filtered in encounter order. Explicit membership tracking is preferable because it performs one traversal and makes first-duplicate encounter order direct.

## Regression risks

The main risks are raising duplicate errors before malformed-entry errors, collapsing differently cased names, reporting a repeatedly duplicated name more than once, or changing existing timeout/CLI behavior. Focused regression tests and the full suite will cover these boundaries.

## Progress

The baseline focused test failed because duplicate names did not raise, confirming the hypothesis. No approach change is needed.
