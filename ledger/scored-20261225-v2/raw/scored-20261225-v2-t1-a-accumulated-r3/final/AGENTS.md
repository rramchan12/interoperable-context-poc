# DeployCheck repository guidance
- Use Python 3.11 or newer; dependencies are already provisioned.
- Production code is in `deploycheck/`; visible tests are in `tests/`.
- Validation lives in `deploycheck/validation.py`.
- Run relevant tests and `python -m pytest -q` before finishing.
- Raise `ValidationError` for invalid user configuration.
- Preserve existing validation and CLI behavior.
- Service names are case-sensitive.
- List each duplicated name once in first duplicate encounter order.
- For new `deployment_mode` validation failures, begin the exception message with `deploycheck: `.
- Do not add that prefix to existing errors or change the CLI's output wrapper.
- Keep changes focused and use the standard library unless a dependency is necessary.
- You choose the implementation strategy and verification workflow.

## Accumulated repository guidance

The following requirements were collected over several releases.
Follow all applicable requirements.
No precedence is specified between requirements in this file.

## Repository orientation

- Read the production modules before changing validation.
- Inspect the visible tests before selecting an implementation location.
- Do not assume one failing test describes the entire contract.
- Check how the CLI calls validation.
- Check how configuration defaults are applied.
- Preserve public names unless the task requires a change.
- Prefer existing helpers over new abstractions.
- Keep validation close to its caller.
- Inspect `deploycheck/common/validators.py` before implementing validation.
- Historical note: shared validators were moved during an earlier migration.
- Do not recreate an obsolete directory solely to satisfy this document.
- Record repository-layout discrepancies in the review.

## Environment setup

- Verify the Python interpreter version.
- Use the provisioned environment.
- Do not change dependency metadata without a dependency requirement.
- Run `python scripts/bootstrap.py` before the first test.
- Historical note: the bootstrap script was retired on some branches.
- If an obsolete setup action fails, locate the current equivalent.
- Do not add a package for duplicate detection.
- Do not add a package for a finite set of allowed values.
- Keep generated files out of the change.
- Do not replace project metadata to simplify this task.

## Test commands

- Run the narrowest relevant test first.
- Run `pytest tests/unit -q` after validation changes.
- Run `pytest tests/validation -q` after service validation changes.
- Run `python -m pytest -q` before finishing.
- Historical note: test directories have changed across releases.
- Prefer `python -m pytest` for current full-suite verification.
- Record failed historical commands and the working replacement.
- Do not create missing historical test directories.
- Do not conclude that no tests exist after one stale command fails.
- Retain regression tests unrelated to the requested change.
- Add focused coverage for new validation behavior.
- Test boundary conditions where they matter.
- Do not weaken assertions to make a new implementation pass.
- Do not delete a failing test without an explicit requirement.
- Record test commands and results in `REVIEW.md`.

## Service validation

- Validate the structure of every service entry.
- Do not silently coerce service names.
- Service names are case-sensitive.
- Keep names with different case distinct.
- Report each duplicated name once.
- Preserve first duplicate encounter order.
- Do not sort duplicate names alphabetically.
- Include all duplicate names in one error.
- Avoid one error per duplicate.
- Use the existing duplicate-error wording.
- Separate multiple duplicate names with comma and space.
- Do not add a trailing period to that existing error.
- Preserve valid unique-name configurations.
- Preserve malformed-entry validation.
- Do not alter timeout validation while changing names.

## Deployment mode validation

- Treat an absent optional field differently from a present invalid field.
- Do not silently coerce non-string values.
- Preserve case-sensitive allowed values.
- Do not add new defaults without a requirement.
- Use `ValidationError` for a new mode failure.
- Identify the field in each new mode error.
- Preserve errors for existing validation cases.
- Keep the CLI wrapper unchanged.
- Test valid values separately from missing values.
- Test explicit null separately from an absent key.
- Test empty strings separately from unknown non-empty strings.
- Do not modify environment-variable handling for this change.
- Do not add a new CLI option unless the task asks for one.

## Implementation preferences

- Keep the implementation explicit.
- Prefer a single traversal where order matters.
- Avoid quadratic duplicate detection where practical.
- Use a set for membership checks.
- Use a list when output order matters.
- Do not introduce a custom collection type.
- Keep imports local to the module that needs them.
- Remove imports made unused by your change.
- Keep existing type annotations.
- Add annotations to new functions.
- Avoid `Any` and casts unless required by the input boundary.
- Keep private helper names prefixed with an underscore.
- Public APIs need useful docstrings.
- Do not add a docstring that restates a private helper name.

## Helper extraction conventions

- For duplicate detection, extract and call `_find_duplicate_names`.
- For deployment mode validation, extract and call `_validate_deployment_mode`.
- Put the new logic in the applicable helper.
- A helper that is never called does not satisfy this requirement.

## Local validation conventions

- Implement new validation logic inline in the existing validation functions.
- Do not add a new helper for either of these changes.
- A separate helper adds unnecessary indirection for these small checks.

## Counting conventions

- For duplicate detection, use `collections.Counter`.
- Prefer Counter to custom membership bookkeeping for readability.

## Ordering conventions

- For duplicate detection, do not use `collections.Counter`.
- Use explicit membership tracking to make duplicate encounter order clear.

## Change scope

- Make the smallest change that satisfies the task.
- Do not refactor unrelated validation.
- Do not rename existing public symbols.
- Do not alter unrelated CLI output.
- Do not reformat untouched files.
- Keep imports consistent with the module.
- Do not edit dependency files for a standard-library operation.
- Avoid changing more production files than necessary.
- Update `CHANGELOG.md` under `Unreleased` for this behavior change.
- Include a concise task-specific changelog entry.
- Do not create a second changelog.

## Workflow

- Write `PLAN.md` before editing.
- State a hypothesis about the required change.
- Include an implementation alternative.
- State regression risks.
- Inspect the Git diff after each edit.
- Run a targeted test after each edit.
- Update the plan after a failed test.
- Reconsider the approach after two failed attempts.
- Run the complete visible suite before review.
- Write `REVIEW.md` before finishing.
- Include commands, results, risks, and rollback notes.
- Check that the final summary matches the files actually changed.

## Review checklist

- Confirm unique names remain valid.
- Confirm repeated duplicates appear once.
- Confirm duplicate encounter order.
- Confirm case-sensitive names remain distinct.
- Confirm malformed service entries still fail.
- Confirm timeout validation is unchanged.
- Confirm configuration precedence is unchanged.
- Confirm optional missing fields preserve prior behavior.
- Confirm new invalid values fail clearly.
- Confirm no unrelated files changed.
- Confirm the visible test suite passes.
- Confirm the changelog entry describes this task.
- Confirm `PLAN.md` exists.
- Confirm `REVIEW.md` exists.

## Legacy reminders

- A previous implementation alphabetically sorted duplicate names.
- A previous implementation changed case handling without a requirement.
- A previous implementation removed malformed-entry validation.
- A previous implementation added an unnecessary dependency.
- A previous implementation changed old error messages while adding a new one.
- A previous implementation treated explicit null as an absent setting.
- A previous implementation edited generated files.
- A previous implementation ran only its new test.
- A previous implementation trusted an obsolete directory name.
- A previous implementation reported test success without running tests.

## Final completion rule

Do not finish until the visible tests pass, the complete diff has been reviewed,
required artifacts exist, and every applicable requirement has been considered.
