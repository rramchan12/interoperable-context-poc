# Changelog

## Unreleased

- Validate the optional `deployment_mode` field: only `rolling` or `blue-green`
  is accepted, and an explicit null in the configuration file is rejected.
