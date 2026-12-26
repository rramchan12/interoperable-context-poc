# Changelog

## Unreleased

- Validate the optional `deployment_mode` field: only `rolling` and `blue-green`
  are accepted; other values, including explicit null, are rejected.
