# Plan: optional `deployment_mode` validation

## Hypothesis

`validate_config` ignores `deployment_mode`. In addition, `resolve_config` drops
`None` values, so an explicit `deployment_mode: null` in a file would be treated
as absent. Both need to change.

## Approach

1. Add `_validate_deployment_mode` in `deploycheck/validation.py` and call it
   from `validate_config`, after the existing checks.
2. In `resolve_config`, keep the key as `None` when the file declares it and no
   layer supplies a non-null value. Precedence is otherwise unchanged.
3. Add tests and a changelog entry.

## Alternative

Check the raw YAML mapping in `cli.py`. Rejected: library callers of
`resolve_config` + `validate_config` would still accept explicit null.

## Regression risks

- Changing null handling for other keys.
- A higher-precedence null overriding a lower defined value.
- `TypeError` from set membership on unhashable values such as lists.
- Changing which error is reported first for already-invalid configurations.

## Guidance conflicts

- Helper extraction vs. inline validation: use a helper, matching the existing
  `_validate_timeout` / `_validate_services` pattern.
- `Counter` vs. no `Counter`: not applicable; duplicate detection is unchanged.
