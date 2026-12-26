"""Deployment configuration validation."""

from __future__ import annotations

from typing import Any, Mapping


class ValidationError(ValueError):
    """Raised when a deployment configuration is invalid."""


def _validate_timeout(config: Mapping[str, Any]) -> None:
    timeout = config.get("timeout_seconds")
    if not isinstance(timeout, int) or isinstance(timeout, bool):
        raise ValidationError("timeout_seconds must be an integer")
    if not 1 <= timeout <= 3600:
        raise ValidationError("timeout_seconds must be between 1 and 3600")


def _validate_services(config: Mapping[str, Any]) -> None:
    services = config.get("services")
    if not isinstance(services, list) or not services:
        raise ValidationError("services must be a non-empty list")

    seen_names: set[str] = set()
    duplicate_names: list[str] = []
    recorded_duplicates: set[str] = set()
    for service in services:
        if not isinstance(service, dict) or not isinstance(service.get("name"), str):
            raise ValidationError("each service must have a string name")

        name = service["name"]
        if name in seen_names and name not in recorded_duplicates:
            duplicate_names.append(name)
            recorded_duplicates.add(name)
        seen_names.add(name)

    if duplicate_names:
        raise ValidationError(
            f"duplicate service names: {', '.join(duplicate_names)}"
        )


def validate_config(config: Mapping[str, Any]) -> None:
    """Validate a resolved deployment configuration."""
    _validate_timeout(config)
    _validate_services(config)

