# Plan

## Hypothesis

`deployment_mode` should be validated as an optional key on the resolved configuration. The existing resolver drops every `None`, so preserving a file-provided `deployment_mode: null` is also required for CLI validation to distinguish that invalid value from an absent key.

## Implementation

1. Preserve an explicit `None` for `deployment_mode` from file configuration without changing the established handling of other keys or adding defaults, environment variables, or CLI arguments.
2. Add and call `_validate_deployment_mode` from `validate_config`, accepting only the exact strings `rolling` and `blue-green` and raising `ValidationError` with the required `deploycheck: ` prefix and field name otherwise.
3. Add focused validation and resolver regression tests, then document the behavior under `Unreleased`.
4. Run targeted tests, the applicable current test layout, and the full visible suite; record review evidence and inspect the final diff.

## Alternative

Validate the raw YAML in the CLI before resolution. This would duplicate validation flow and would not protect callers of `resolve_config` plus `validate_config`, so preserving this one field through resolution is narrower and more consistent.

## Regression risks

- Accidentally treating an absent field as invalid.
- Losing case sensitivity or coercing non-string values.
- Changing generic `None` handling or configuration precedence.
- Changing existing timeout, service, or CLI error behavior.

## Verification note

This branch has no `scripts/bootstrap.py`, `deploycheck/common/validators.py`, `tests/unit`, or `tests/validation`; the current equivalents are the provisioned Python environment, `deploycheck/validation.py`, and the flat `tests/test_*.py` suite. The historical `tests/unit` command therefore failed with a missing-path error; targeted tests in the current layout passed.
