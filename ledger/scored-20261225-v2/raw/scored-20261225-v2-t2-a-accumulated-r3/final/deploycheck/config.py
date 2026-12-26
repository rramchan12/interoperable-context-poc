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


def resolve_config(sources: ConfigSources) -> dict[str, Any]:
    """Resolve values using defaults < file < environment < CLI precedence."""
    resolved: dict[str, Any] = {}
    resolved.update(_defined(sources.defaults))
    resolved.update(_defined(sources.file_values))
    if (
        "deployment_mode" in sources.file_values
        and sources.file_values["deployment_mode"] is None
    ):
        resolved["deployment_mode"] = None
    resolved.update(_defined(sources.environment))
    resolved.update(_defined(sources.cli))
    return resolved

