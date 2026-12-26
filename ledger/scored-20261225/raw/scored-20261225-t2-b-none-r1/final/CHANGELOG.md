# Changelog

## Unreleased

- Validate the optional `deployment_mode` field: when present, it must be
  `rolling` or `blue-green`; explicit null and other values are rejected.
