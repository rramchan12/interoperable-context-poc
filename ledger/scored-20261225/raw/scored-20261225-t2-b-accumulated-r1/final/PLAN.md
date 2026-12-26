# Plan: optional `deployment_mode` validation

## Hypothesis

A validator alone is not enough. `resolve_config` drops `None` values, so
`deployment_mode: null` in a file would look absent to the CLI.
`deploycheck/config.py` must keep that one explicit null.

## Approach

- Add `_validate_deployment_mode` in `validation.py`, called last so existing
  errors keep priority.
- In `resolve_config`, keep a file-level null `deployment_mode` only when no
  source supplies a non-null value, so precedence is unchanged.
- Add tests to the existing test files and a changelog entry.

## Alternative

Inspect the raw file mapping in `cli.py`. Rejected: library callers of
`resolve_config` + `validate_config` would still accept explicit null.

## Regression risks

- Null handling for other keys changes (`timeout_seconds: null` must still fall
  back to the default).
- Unhashable values (list, mapping) raise `TypeError`.
- Existing error messages or their order change.
