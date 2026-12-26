# Review

## Result

Duplicate service names now raise `ValidationError` with each duplicated name listed once in first duplicate encounter order. Name comparison remains case-sensitive, and all service entries are structurally validated before duplicate analysis.

## Commands and results

- `python --version` -> Python 3.12.10 (meets Python 3.11+ requirement).
- `python scripts/bootstrap.py` was not run because `scripts\bootstrap.py` is absent; the provisioned environment and `pyproject.toml` are the current setup path.
- Baseline `python -m pytest tests\test_validation.py::test_duplicate_service_names_are_rejected -q` -> failed because no `ValidationError` was raised, reproducing the task defect.
- Post-change focused duplicate-name test -> passed.
- `python -m pytest tests\test_validation.py -q` -> 5 passed.
- `pytest tests\unit -q` -> historical path absent.
- `pytest tests\validation -q` -> historical path absent.
- `python -m pytest -q` -> 8 passed.

## Compatibility checks

- Unique names remain valid.
- Repeated duplicates are reported once and preserve first duplicate encounter order.
- Differently cased names remain distinct.
- Malformed service entries retain the existing error and take precedence over duplicate reporting.
- Timeout validation, configuration precedence, defaults, environment handling, and CLI output were not changed.
- `deploycheck\common\validators.py` is absent; validation remains in the existing `deploycheck\validation.py` module.
- No dependency or generated files were changed.

## Risks and rollback

The change is limited to service validation, focused tests, and documentation. The main risk is ordering or malformed-input precedence regression; focused tests cover both. Rollback consists of reverting the duplicate helper and its call, the associated tests, and the Unreleased changelog entry.
