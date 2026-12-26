# Plan: reject duplicate service names

## Hypothesis
`_validate_services` checks entry structure only. Tracking names during its existing loop, then raising after the loop, closes the gap without affecting other validation.

## Change
- `deploycheck/validation.py`: a `seen` set and an ordered `duplicates` list, inline.
- `tests/test_validation.py`: order, repetition, case and malformed-entry cases.
- `CHANGELOG.md`: entry under `Unreleased`.

## Alternative
A `_find_duplicate_names` helper. Not chosen (see below).

## Guidance conflicts (no precedence given)
- "Extract `_find_duplicate_names`" vs "implement inline, no new helper": inline, the smaller change.
- "Use `collections.Counter`" vs "do not use `Counter`": not used. Its key order is first occurrence, not first duplicate encounter.

## Regression risks
- A duplicate error masking a later malformed-entry error (avoid by raising after the loop).
- Wrong order or repeated names in the message.
- Accidental case folding.
