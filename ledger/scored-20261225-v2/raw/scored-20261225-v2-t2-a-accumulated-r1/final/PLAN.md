# Plan

## Hypothesis

`validate_config` currently ignores `deployment_mode`. Calling a focused `_validate_deployment_mode` helper from that existing validation entry point can distinguish an absent key from a present invalid value without changing configuration resolution, CLI behavior, or existing timeout and service validation.

## Implementation

1. Add presence-sensitive, case-sensitive validation accepting only the strings `rolling` and `blue-green`.
2. Add focused tests for missing, valid, explicit null, non-string, empty, unknown, and case-variant values, including the required error prefix and field name.
3. Add an `Unreleased` changelog entry and run targeted and complete test suites.

## Alternative

The check could be written inline in `validate_config`, but a private helper keeps the field contract isolated and follows the repository's deployment-mode helper convention.

## Regression risks

- Treating an absent field as invalid would break existing configurations.
- Using `config.get` alone could incorrectly equate an absent field with explicit null.
- Changing source resolution could alter precedence or null handling outside validation.
- Reordering existing checks could change which legacy error is reported first.

## Progress

The first focused resolution test failed because `_defined` removed `deployment_mode: None`, confirming that validation alone cannot distinguish YAML null from an absent field. The implementation is refined to preserve `None` only for a present `deployment_mode` key while retaining existing omission behavior for all other keys.

