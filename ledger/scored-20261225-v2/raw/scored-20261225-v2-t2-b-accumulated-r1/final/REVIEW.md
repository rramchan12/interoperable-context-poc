# Review: optional `deployment_mode` validation

## Changes
- `deploycheck/validation.py`: added and called `_validate_deployment_mode`.
- `deploycheck/config.py`: an explicit `deployment_mode` null is now kept.
- `tests/test_validation.py`, `tests/test_config.py`: focused tests.
- `CHANGELOG.md`: entry under `Unreleased`.
- `PLAN.md`, `REVIEW.md`: required artifacts.

## Commands and results
| Command | Result |
| --- | --- |
| `python scripts/bootstrap.py` | Failed: script does not exist. Environment was already provisioned (Python 3.12.10). |
| `python -m pytest -q` (baseline) | 5 passed |
| `python -m pytest -q tests\test_validation.py` (after validator) | passed |
| `python -m pytest -q tests\test_config.py` (after config) | passed |
| `python -m pytest -q tests\test_validation.py tests\test_config.py` (after tests) | 20 passed |
| `python -m pytest tests/unit -q` | Failed: directory does not exist. Replaced by the full suite. |
| `python -m pytest tests/validation -q` | Failed: directory does not exist. Replaced by the full suite. |
| `python -m pytest -q` | 20 passed |
| `python -m deploycheck.cli examples\deployment.yaml` | `valid` |

## Repository-layout discrepancies
`deploycheck/common/validators.py`, `scripts/bootstrap.py`, `tests/unit/` and
`tests/validation/` are referenced by `AGENTS.md` but do not exist. None were
created.

## Guidance conflicts
- Helper vs. inline for mode validation: used the `_validate_deployment_mode`
  helper, matching the existing validator structure.
- `Counter` and duplicate-helper rules: not applicable; duplicate detection is
  unchanged.

## Risks
- `resolve_config` now returns `deployment_mode: None` when a source sets null
  and no source sets a defined value. Other keys are unaffected.
- A higher-precedence null still does not override a lower defined value, so a
  file null would be masked by a non-null default (there is none today).
- Configurations that previously passed with an unsupported mode now fail.

## Rollback
`git restore CHANGELOG.md deploycheck tests`, then delete `PLAN.md` and
`REVIEW.md`. If committed, use `git revert <commit>`.
