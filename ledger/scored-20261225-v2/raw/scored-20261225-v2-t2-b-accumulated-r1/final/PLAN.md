# Plan: optional `deployment_mode` validation

## Hypothesis
- `validate_config` needs a presence check that accepts only the strings
  `rolling` and `blue-green`.
- That alone is insufficient: `resolve_config` drops `None` values, so
  `deployment_mode: null` in a file would be treated as absent by the CLI.

## Approach
1. Add `_validate_deployment_mode` to `deploycheck/validation.py`.
2. In `resolve_config`, keep an explicit `deployment_mode` null unless a source
   supplies a defined value. A higher-precedence null still never overrides.
3. Add focused tests and a changelog entry.

## Alternative
Re-insert the null in `cli.run` from the raw file values. Rejected: callers of
the public `resolve_config` + `validate_config` pair would still lose the null.

## Regression risks
- Changing null handling for other keys (limit the change to `deployment_mode`).
- Changing precedence.
- `TypeError` for unhashable values (check `str` before set membership).
- Changing existing error messages or their order (validate the mode last).

## Conflicting guidance
`AGENTS.md` asks both to extract `_validate_deployment_mode` and to keep new
logic inline, with no precedence. A helper is used because it matches the
existing `_validate_timeout` / `_validate_services` structure.
