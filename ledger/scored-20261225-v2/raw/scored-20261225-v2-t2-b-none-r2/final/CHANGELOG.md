# Changelog

## Unreleased

- Validate the optional `deployment_mode` field: only `rolling` and `blue-green`
  are accepted; explicit null and other values are rejected.
