"""Configuration loading and precedence."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping


@dataclass(frozen=True)
class ConfigSources:
    defaults: Mapping[str, Any] = field(default_factory=dict)
    file_values: Mapping[str, Any] = field(default_factory=dict)
    environment: Mapping[str, Any] = field(default_factory=dict)
    cli: Mapping[str, Any] = field(default_factory=dict)


def _defined(values: Mapping[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in values.items() if value is not None}


def _defined_in_file(values: Mapping[str, Any]) -> dict[str, Any]:
    defined = _defined(values)
    # An explicit null must reach validation instead of looking like an absent field.
    if "deployment_mode" in values:
        defined["deployment_mode"] = values["deployment_mode"]
    return defined


def resolve_config(sources: ConfigSources) -> dict[str, Any]:
    """Resolve values using defaults < file < environment < CLI precedence."""
    resolved: dict[str, Any] = {}
    for values in (
        _defined(sources.defaults),
        _defined_in_file(sources.file_values),
        _defined(sources.environment),
        _defined(sources.cli),
    ):
        resolved.update(values)
    return resolved

