# Plan: optional `deployment_mode` validation

## Hypothesis

Two changes are needed:

1. `validation.py` must reject a present `deployment_mode` that is not exactly
   `rolling` or `blue-green`.
2. `resolve_config` discards `None`, so an explicit `deployment_mode: null` in the
   file would look absent. It must survive resolution when no layer supplies a
   value.

## Approach

- `config.py`: keep a file-level null for `deployment_mode` only, using
  `setdefault`, so no non-null value is ever overridden.
- `validation.py`: add `_validate_deployment_mode` and call it after the existing
  checks, so existing errors are still reported first.
- Add focused tests and a changelog entry.

## Alternative

Check the raw file mapping in `cli.py`. Rejected: callers of the public
`resolve_config` / `validate_config` functions would still accept a file null,
and validation would be split across modules.

## Guidance conflict

"Extract and call `_validate_deployment_mode`" conflicts with "implement inline,
do not add a new helper", and no precedence is given. The helper is chosen because
it matches `_validate_timeout` and `_validate_services`.

The duplicate-detection rules (helper, `Counter` or not) do not apply: duplicate
detection is not being changed.

## Regression risks

- Changing how `None` behaves for other keys or layers (for example, an unset
  `--timeout-seconds`).
- Changing precedence or the order of existing errors.
- `TypeError` on unhashable values such as lists or mappings.
