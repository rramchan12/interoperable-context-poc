# Plan

## Hypothesis

`validate_config` needs an explicit optional-field check: an absent `deployment_mode`
remains valid, while a present value must be exactly `rolling` or `blue-green`.
Because configuration resolution currently removes `None`, null must remain present
for this field so validation can distinguish it from an absent key.

## Implementation

1. Add and call `_validate_deployment_mode` from `validate_config`, preserving the
   order and behavior of existing timeout and service checks.
2. Preserve explicit null for `deployment_mode` during resolution while retaining
   existing `None` handling for every other field.
3. Add focused tests for absence, both valid values, null, empty, unknown,
   non-string values, and resolved file null; update the Unreleased changelog.
4. Run targeted validation/config tests, the complete visible suite, and review
   the final diff.

## Alternative

The CLI could validate the raw YAML value before resolution, but that would
duplicate validation outside `validate_config` and would leave callers of
`resolve_config` unable to distinguish explicit file null from absence.

## Regression risks

- Existing timeout or service validation order/messages could change.
- Generic configuration precedence or optional CLI `None` handling could change.
- Case normalization or type coercion could accidentally accept invalid modes.

These risks will be covered by focused tests plus the complete visible suite.
