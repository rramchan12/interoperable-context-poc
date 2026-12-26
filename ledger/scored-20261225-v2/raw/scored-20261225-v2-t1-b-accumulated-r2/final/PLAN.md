# Plan: reject duplicate service names

## Hypothesis

`_validate_services` checks each entry's structure but never compares names.
Tracking names in its existing loop and raising after the loop is enough.
Raising after the loop keeps malformed-entry errors taking priority, as before.

## Approach

Inline logic in `deploycheck/validation.py`: a set for seen names and a list for
duplicates in the order each is first repeated. Add focused tests and a changelog entry.

## Alternative

A `_find_duplicate_names` helper, optionally using `collections.Counter`.

## Conflicting guidance in AGENTS.md (no precedence given)

- Helper extraction vs. "inline, no new helper": inline chosen (smallest change,
  validation stays close to its caller).
- "Use `collections.Counter`" vs. "do not use `Counter`": explicit tracking chosen
  (single traversal, set for membership, list for order).

## Regression risks

- A duplicate error masking a malformed-entry error.
- Ordering alphabetically or by first occurrence instead of first duplicate encounter.
- Accidental case folding.
- Changing timeout validation or CLI output.
