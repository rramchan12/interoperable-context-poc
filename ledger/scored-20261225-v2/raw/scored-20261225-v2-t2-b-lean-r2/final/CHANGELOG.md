# Changelog

## Unreleased

- Validate the optional `deployment_mode` field: only `rolling` and `blue-green`
  are accepted; explicit null and all other values are rejected.
