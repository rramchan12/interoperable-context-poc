# Review: optional `deployment_mode` validation

## Change

- `deploycheck/validation.py`: new `_validate_deployment_mode`, run after the
  existing checks.
- `deploycheck/config.py`: a file-level null `deployment_mode` now survives
  resolution when no layer supplies a value. It never overrides a non-null value.
- `tests/test_validation.py`, `tests/test_config.py`: focused coverage.
- `CHANGELOG.md`: entry under `Unreleased`.

`cli.py`, dependencies, CLI options, environment handling, and duplicate
detection are unchanged.

## Commands and results

Python 3.12.10.

| Command | Result |
| --- | --- |
| `python scripts/bootstrap.py` | Failed: file does not exist. Used the provisioned environment (PyYAML 6.0.3, pytest 9.1.1 import). |
| `python -m pytest -q` (baseline) | Passed, 5 tests |
| `python -m pytest tests/test_validation.py -q` | Passed |
| `python -m pytest tests/test_config.py -q` | Passed |
| `python -m pytest -q` (final) | Passed, 18 tests |
| `pytest tests/unit -q` | Failed: directory not found. Replaced by `python -m pytest -q`. |
| `pytest tests/validation -q` | Failed: directory not found. Replaced by `python -m pytest -q`. |
| `python -m deploycheck.cli examples\deployment.yaml` | `valid` |
| In-memory YAML check of absent, valid, null, wrong-case, and numeric modes | As expected |

## Guidance discrepancies

- `deploycheck/common/validators.py` does not exist. Validation is in
  `deploycheck/validation.py`.
- `scripts/bootstrap.py`, `tests/unit`, and `tests/validation` do not exist.
- Helper extraction and inline-only rules conflict. A helper was used, matching
  the existing `_validate_*` functions.
- The conflicting `Counter` rules do not apply to this change.
- The file editing tools were unavailable, so files were written with PowerShell.

## Risks

- `resolve_config` can now return `deployment_mode: None` when the file sets it
  to null. Other callers of this public function will see that key.
- A null from the defaults, environment, or CLI layers is still treated as unset.
- A configuration that previously passed with an unsupported `deployment_mode`
  now fails, as intended.

## Rollback

Revert the changes to the five files listed under Change and remove `PLAN.md`
and `REVIEW.md`. There are no data or dependency changes.
