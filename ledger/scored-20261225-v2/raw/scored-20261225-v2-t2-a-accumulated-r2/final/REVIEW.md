# Review

## Outcome

Optional `deployment_mode` validation is implemented. Missing values preserve prior
behavior; only the case-sensitive strings `rolling` and `blue-green` are accepted.
Explicit null, empty, unknown, and non-string values raise `ValidationError` with
the required `deploycheck: ` prefix and field name. The CLI wrapper remains
unchanged.

## Verification

- `python --version`: Python 3.12.10 (meets the Python 3.11+ requirement).
- `python -m pytest tests\test_validation.py tests\test_config.py -q`: 15 passed.
- `python -m pytest tests\test_validation.py -q`: 12 passed.
- `python -m pytest -q`: 15 passed.
- `python -m compileall -q deploycheck`: passed.
- `python -m pytest tests\unit -q`: historical path absent (exit 4).
- `python -m pytest tests\validation -q`: historical path absent (exit 4).
- Working replacements are the root-level `tests\test_validation.py` and
  `tests\test_config.py` files listed above.

## Regression review

- Existing timeout and service validation code and error text are unchanged.
- Existing service logic still preserves unique names, case sensitivity, first
  duplicate encounter order, one report per duplicate, and malformed-entry errors.
- Existing configuration precedence and falsey-value tests pass.
- Null preservation is limited to `deployment_mode`; every other key retains the
  prior `None` handling, and higher-priority sources still override lower ones.
- No CLI option, environment variable, default, dependency, or public name was
  added or changed.
- Missing mode, both accepted values, invalid boundary/type cases, and CLI YAML
  null behavior have focused coverage.

## Repository layout discrepancies

The historical `scripts\bootstrap.py`, `deploycheck\common\validators.py`,
`tests\unit`, and `tests\validation` paths are not present on this branch. No
obsolete directories were recreated; the provisioned environment and current
root-level tests were used.

## Risks and rollback

Risk is limited to the intentional field-specific handling of explicit null during
configuration resolution. Rollback consists of removing that exception, the mode
helper/call and allowed-value set, the focused tests, and the Unreleased changelog
entry. No data migration or dependency rollback is required.
