# Plan: reject duplicate service names

## Hypothesis
`_validate_services` checks each entry's structure but never compares names.
Tracking names in its existing loop and raising after the loop fixes this.

## Approach
- Inline in `deploycheck/validation.py`: a `set` for seen names, a `list` for duplicates.
- Raise `duplicate service names: a, b` after all entries pass the structure check.
- Add focused tests to `tests/test_validation.py` and a `CHANGELOG.md` entry.

## Alternative
A `_find_duplicate_names` helper (with or without `collections.Counter`).

## Conflicting guidance (no precedence given)
- Extract `_find_duplicate_names` vs. implement inline: inline chosen (smallest change).
- Use `Counter` vs. do not use `Counter`: explicit tracking chosen (clear encounter order,
  matches the set/list and single-traversal preferences).

## Regression risks
- Malformed entries following a duplicate must still report the structure error.
- Case must stay significant.
- Timeout validation must still run first.
