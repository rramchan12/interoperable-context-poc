# Review: optional `deployment_mode` validation

## Changes

- `deploycheck/validation.py`: new `_validate_deployment_mode`, run last.
- `deploycheck/config.py`: a file-level null `deployment_mode` now survives
  resolution when no source supplies a non-null value.
- Tests in `tests/`, plus a `CHANGELOG.md` entry.

## Commands and results

| Command | Result |
| --- | --- |
| `python scripts/bootstrap.py` | Failed: script does not exist. No replacement needed; environment already provisioned. |
| `python -m pytest -q` (baseline) | Passed, 5 tests |
| `python -m pytest tests\\test_validation.py` | Passed |
| `python -m pytest tests\\test_config.py` | Passed |
| `python -m pytest tests\\test_validation.py tests\\test_config.py` | Passed, 18 tests |
| `python -m pytest -q` (final) | Passed, 18 tests |
| `pytest tests/unit -q` | Failed: directory does not exist. Replaced by `python -m pytest -q`. |
| `pytest tests/validation -q` | Failed: directory does not exist. Replaced by `python -m pytest -q`. |
| `python -m deploycheck.cli examples\\deployment.yaml` | `valid`, exit 0 |

Pytest runs used `-p no:cacheprovider`. Python is 3.12.10.

A combined command that also included a temporary-file CLI check was denied
because no one could approve it. That check was dropped;
`test_cli_rejects_explicit_null_deployment_mode` covers the same path.

## Discrepancies in repository guidance

- `deploycheck/common/validators.py`, `scripts/bootstrap.py`, `tests/unit` and
  `tests/validation` do not exist. None were created.
- The guidance both requires a `_validate_deployment_mode` helper and forbids a
  new helper. The helper was chosen to match the existing `_validate_*`
  functions.
- The Counter/no-Counter conflict does not apply: duplicate detection is
  unchanged.

## Risks

- `resolve_config` output now includes `deployment_mode: None` when the file sets
  it to null. Library callers that do not validate will see that key.
- A file null overridden by a non-null higher-precedence value is not rejected,
  which follows existing precedence. The CLI has no such override.

## Rollback

Revert the changes to the files listed above. No data or dependency changes.
