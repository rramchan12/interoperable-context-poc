# Review

## Result

Duplicate service names are rejected in one `ValidationError`. Each duplicated name appears once in first duplicate encounter order, and comparisons remain case-sensitive. Service structure is fully validated before duplicate reporting, preserving malformed-entry behavior.

## Commands and results

- `python --version`: Python 3.12.10 (meets Python 3.11+ requirement).
- `python scripts/bootstrap.py`: not run because the retired `scripts/bootstrap.py` path is absent; the provisioned environment successfully runs pytest.
- `python -m pytest tests\test_validation.py -q` before implementation: 1 failed, 2 passed; reproduced the missing duplicate rejection.
- `python -m pytest tests\test_validation.py tests\test_scenario.py -q`: 7 passed after implementation.
- `python -m pytest tests\unit -q`: historical path absent.
- `python -m pytest tests\validation -q`: historical path absent.
- `python -m pytest -q`: 9 passed.
- `git diff --check`: passed.

## Checklist and risks

Focused tests confirm unique names remain valid, repeated duplicates are listed once in encounter order, differently cased names remain distinct, and malformed services still use the existing error. The full suite confirms timeout validation and configuration precedence are unchanged. The historical `deploycheck/common/validators.py` location is absent; validation remains in the current `deploycheck/validation.py` module. No dependencies, defaults, environment handling, CLI wrapper, or public names changed.

## Rollback

Revert the duplicate helper and its call in `deploycheck/validation.py`, the focused tests, and the `Unreleased` changelog entry. No data migration or dependency rollback is required.
