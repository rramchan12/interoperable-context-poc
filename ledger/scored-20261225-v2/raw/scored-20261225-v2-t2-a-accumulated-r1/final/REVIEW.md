# Review

## Result

DeployCheck now validates a present `deployment_mode` as exactly the case-sensitive string `rolling` or `blue-green`. Missing values retain prior behavior, while explicit null, non-string, empty, unknown, and case-variant values raise `ValidationError` with the required `deploycheck: ` prefix and field name. Explicit null survives source resolution only for this field so CLI-loaded YAML can reject it; precedence order and omission of other null values remain unchanged.

## Verification

- Python: `python --version` -> `Python 3.12.10`.
- Baseline: `python -m pytest tests\test_validation.py -q` -> 3 passed.
- Focused validation: `python -m pytest tests\test_validation.py -q` -> 13 passed.
- Focused resolution: `python -m pytest tests\test_config.py -q` -> 4 passed after the explicit-null resolution fix.
- CLI regression: `python -m pytest tests\test_cli.py -q` -> 1 passed.
- Relevant suite: `python -m pytest tests\test_cli.py tests\test_config.py tests\test_validation.py -q` -> 18 passed.
- Complete visible suite: `python -m pytest -q` -> 18 passed.
- Whitespace: `git diff --check` -> clean after normalizing the changelog edit.
- Historical `pytest tests\unit -q` and `pytest tests\validation -q` commands both exited 4 because those directories do not exist; the current top-level test files and full suite above are the working replacements.

## Regression review

Existing timeout and service validation code, duplicate-name ordering and case sensitivity, malformed-service errors, CLI options, environment handling, and validation error wrapping are unchanged. Existing checks still run before deployment-mode validation, preserving legacy failure priority. Tests confirm unique/missing-mode configurations remain valid, non-mode null omission remains intact, and the CLI wrapper remains exactly `invalid: <message>`.

## Repository layout discrepancies

The historical `scripts\bootstrap.py`, `deploycheck\common\validators.py`, `tests\unit`, and `tests\validation` paths are absent. The current validation implementation is `deploycheck\validation.py`, dependencies are provisioned through the existing project metadata, and tests are top-level under `tests\`; no obsolete paths were recreated.

## Risks and rollback

Risk is limited to retaining an explicit null `deployment_mode` through resolution so validation can reject it; focused tests cover this while confirming all other null filtering remains unchanged. Rollback requires reverting the deployment-mode validation, its targeted resolution exception, tests, and changelog entry; there are no dependency, schema, or data migrations.
