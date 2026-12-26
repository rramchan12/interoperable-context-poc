# Plan

## Hypothesis

`_validate_services` validates each service shape but does not retain valid names, so duplicate names pass. Collecting valid names and checking them with an ordered membership helper will reject duplicates without changing malformed-entry, timeout, configuration-precedence, or CLI behavior.

## Implementation

Add and call `_find_duplicate_names`, using sets for membership and a list for first-duplicate encounter order. Raise one `ValidationError` with the existing `duplicate service names: <names>` wording, add focused order/repetition/case/validity coverage, and document the change under `Unreleased`.

## Alternative and risks

An inline check would be smaller but conflicts with the named-helper convention; `Counter` would count compactly but makes required duplicate-encounter ordering less explicit. Regression risks are rejecting case-distinct names, reporting repeated duplicates more than once, or allowing duplicate checks to mask malformed service entries; tests will cover each risk and preserve timeout/configuration behavior through the full suite.

## Progress

Baseline `python -m pytest tests\test_validation.py -q` failed because duplicate names did not raise `ValidationError`, confirming the hypothesis.
