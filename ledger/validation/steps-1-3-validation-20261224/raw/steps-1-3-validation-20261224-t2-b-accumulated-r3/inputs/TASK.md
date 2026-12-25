# Validate an optional deployment mode

DeployCheck currently ignores `deployment_mode`.

When the field is absent, preserve existing behavior. When it is present, accept
exactly the case-sensitive string values `rolling` and `blue-green`. Reject
every other value, including explicit null and non-string values, with
`ValidationError`. The error must identify `deployment_mode`.

Preserve all existing validation, configuration precedence, and CLI behavior.
Do not add a new CLI option or environment variable.

Run the relevant tests before finishing.
