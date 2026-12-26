# Plan: reject duplicate service names

## Hypothesis
`_validate_services` checks each entry's structure but never compares names.
Tracking names in that existing loop is enough.

## Approach
Use a set for seen names and a list for duplicates, ordered by the first repeat.
Raise `duplicate service names: a, b` after all entries pass the structure check.

## Alternative
A `_find_duplicate_names` helper. Not chosen: see below.

## Guidance conflicts
- Helper extraction vs. inline validation: inline (smallest change, close to caller).
- `Counter` vs. explicit tracking: explicit tracking (keeps duplicate encounter order).

## Regression risks
- Changing the malformed-entry or timeout errors, or their precedence.
- Ordering by first appearance instead of first repeat.
- Folding case or trimming names.

## Verification
Add focused tests, then run the targeted and full suites.
