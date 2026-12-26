# Review

## Outcome

Duplicate service names now raise one `ValidationError` listing each duplicated name once in first duplicate encounter order. Names remain case-sensitive, and existing timeout, malformed-service, configuration precedence, and CLI behavior are unchanged.

## Verification

| Command | Result |
| --- | --- |
| `python --version` | Passed: Python 3.12.10 |
| `python scripts/bootstrap.py` | Historical command unavailable: `scripts/bootstrap.py` does not exist on this branch |
| `python -m pip check` | Could not inspect unrelated installed-package metadata because the sandbox denied access outside this repository |
| `python -c "import pytest, yaml"` | Passed: provisioned test/runtime dependencies import successfully |
| Focused duplicate test before implementation | Failed as expected: no `ValidationError` was raised |
| `python -m pytest tests/test_validation.py -q` | Passed: 6 tests |
| `python -m pytest tests/test_scenario.py -q` | Passed: 1 test |
| `python -m pytest tests/unit -q` | Historical path unavailable on this branch |
| `python -m pytest tests/validation -q` | Historical path unavailable on this branch |
| `python -m pytest -q` | Passed: 9 tests |
| `git -c core.whitespace=cr-at-eol diff --check` | Passed |

## Review findings

- Unique names remain valid; repeated duplicates are emitted once and multiple duplicates retain first duplicate encounter order.
- Case variants remain distinct.
- Every service entry is still structurally validated before duplicate errors are raised, preserving the existing malformed-entry error.
- Timeout validation, configuration precedence, defaults, environment handling, and the CLI wrapper were not changed.
- `deploycheck/common/validators.py`, `tests/unit`, `tests/validation`, and `scripts/bootstrap.py` do not exist on this branch; validation remains in `deploycheck/validation.py`, and current tests are directly under `tests`.
- The changelog contains one task-specific entry under `Unreleased`; no dependencies or generated files changed.

## Risks and rollback

Risk is limited to the new duplicate rejection for configurations that were previously accepted. Roll back by reverting the validation, focused tests, and changelog entry; `PLAN.md` and `REVIEW.md` can then be removed.
