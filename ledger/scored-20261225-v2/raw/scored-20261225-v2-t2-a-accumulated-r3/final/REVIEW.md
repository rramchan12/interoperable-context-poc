# Review

## Outcome

Optional `deployment_mode` validation is implemented. An absent key remains valid; only the exact case-sensitive strings `rolling` and `blue-green` are accepted. Explicit null, non-string, empty, unknown, and differently cased values raise `ValidationError` beginning with `deploycheck: ` and identifying `deployment_mode`.

File-provided null is retained through configuration resolution for this field so the CLI can reject it, while existing null handling for other keys and defaults < file < environment < CLI precedence remain unchanged.

## Commands and results

- `python --version`: Python 3.12.10, satisfying the Python 3.11+ requirement.
- Bootstrap/layout inspection: `scripts/bootstrap.py` and `deploycheck/common/validators.py` are absent on this branch; active validation is in `deploycheck/validation.py`.
- `python -m pytest tests\test_validation.py tests\test_config.py -q`: passed (18 tests).
- `python -m pytest tests\unit -q`: failed because the historical `tests/unit` path does not exist; the current flat test layout was used instead.
- CLI integration script invoking `deploycheck.cli.run`: absent, `rolling`, and `blue-green` cases passed; null and integer cases returned the unchanged `invalid: ...` wrapper with the new prefixed field error.
- `python -m pytest -q`: passed (18 tests).
- Preservation script: unique and case-distinct names remained valid; repeated duplicates were reported once in first duplicate encounter order; malformed services, timeout errors, and configuration precedence retained their existing behavior.
- `git diff --check`: passed.

The historical `tests/validation` path is also absent and was not applicable because service validation was not changed.

## Risks

The resolver has one deliberate field-specific exception to its general null filtering. It is limited to `deployment_mode` from file values, and focused tests verify other null handling remains unchanged. Existing validators execute before the new optional-field validator, preserving prior error precedence.

## Rollback

Revert the focused changes in `deploycheck/validation.py` and `deploycheck/config.py`, along with their tests and the `Unreleased` changelog entry. No dependency, CLI option, environment variable, or metadata rollback is needed.
