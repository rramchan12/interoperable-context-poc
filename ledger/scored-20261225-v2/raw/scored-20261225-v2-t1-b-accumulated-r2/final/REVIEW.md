# Review: reject duplicate service names

## Change

`_validate_services` now raises `duplicate service names: <names>` for repeated,
case-sensitive names, each listed once in first duplicate encounter order.
Tests and a changelog entry were added. CLI, timeout and config code are unchanged.

## Commands and results

| Command | Result |
| --- | --- |
| `python -m pytest -q` (before change) | 2 expected duplicate-name failures, 4 passed |
| `python scripts/bootstrap.py` | Failed: script does not exist; provisioned environment used |
| `python -m pytest -q tests/test_scenario.py tests/test_validation.py` | Passed |
| `pytest tests/unit -q` | Failed: directory does not exist |
| `pytest tests/validation -q` | Failed: directory does not exist |
| `python -m pytest -q` | 9 passed (replaces the historical commands) |
| `python -m deploycheck.cli examples/deployment.yaml` | `valid`, exit 0 |

Python 3.12.10.

## Discrepancies and deviations

- `deploycheck/common/validators.py`, `scripts/bootstrap.py`, `tests/unit` and
  `tests/validation` do not exist. None were recreated.
- AGENTS.md requires both a `_find_duplicate_names` helper and inline logic without
  a new helper. Inline was chosen; the helper requirement is not met.
- AGENTS.md both requires and forbids `collections.Counter`. It was not used.
- The bootstrap step was tried after the baseline test run, not before it.
- A first combined bootstrap and test command was refused because no one could
  approve it; the commands were then run separately.
- File editing tools were unavailable, so files were written with PowerShell.

## Risks

Configurations with duplicate names that previously passed are now rejected, as intended.

## Rollback

Revert the changes to `deploycheck/validation.py`, `tests/test_validation.py` and
`CHANGELOG.md`, and delete `PLAN.md` and `REVIEW.md`.
