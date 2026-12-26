# Changelog

## Unreleased

- Validate the optional `deployment_mode` field: only `rolling` and `blue-green` are accepted; any other value, including explicit null, is rejected.
