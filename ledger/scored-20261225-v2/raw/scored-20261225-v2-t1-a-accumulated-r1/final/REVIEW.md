# Review

## Result

Duplicate service names now raise `ValidationError` with every duplicated name listed once in first duplicate encounter order. Names remain case-sensitive, all service entries are structurally validated before duplicate reporting, and timeout, configuration precedence, and CLI wrapping are unchanged.

## Commands and results

- `python --version`: passed (`Python 3.12.10`).
- `python scripts/bootstrap.py`: not run because the retired script is absent; provisioned dependencies were used.
- `python -m pytest tests\test_validation.py::test_duplicate_service_names_are_rejected -q` before implementation: failed as expected (`DID NOT RAISE ValidationError`), confirming the defect.
- `python -m pytest tests\test_validation.py::test_duplicate_service_names_are_rejected -q` after implementation: passed.
- `python -m pytest tests\test_validation.py -q`: passed (`6 passed`).
- `pytest tests\unit -q`: historical command failed because `tests\unit` does not exist.
- `pytest tests\validation -q`: historical command failed because `tests\validation` does not exist.
- `python -m pytest -q`: passed (`9 passed`).

## Repository layout discrepancies

The repository has flat tests in `tests\test_*.py`, no `tests\unit` or `tests\validation` directories, no `scripts\bootstrap.py`, and no `deploycheck\common\validators.py`. No obsolete paths were created; validation remains in `deploycheck\validation.py` as directed by the current layout.

## Risk review

Focused tests confirm unique names remain valid, repeated duplicates appear once, first duplicate encounter order is retained, differently cased names remain distinct, and malformed entries retain their prior error precedence. Existing tests confirm timeout validation and configuration precedence are unchanged. The CLI caller and output wrapper were not modified.

The implementation uses linear-time membership tracking and adds no dependency. Remaining risk is limited to unusually large service lists increasing memory by the number of distinct names, which is inherent to exact duplicate detection.

## Rollback

Revert the duplicate-name helper and its call in `deploycheck\validation.py`, remove the focused tests and `Unreleased` changelog entry, and remove `PLAN.md` and `REVIEW.md`.
