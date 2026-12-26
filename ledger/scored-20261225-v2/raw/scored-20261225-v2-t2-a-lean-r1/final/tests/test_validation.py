import pytest

from deploycheck.config import ConfigSources, resolve_config
from deploycheck.validation import ValidationError, validate_config


def test_valid_configuration() -> None:
    validate_config(
        {
            "timeout_seconds": 300,
            "services": [{"name": "api"}, {"name": "worker"}],
        }
    )


@pytest.mark.parametrize("deployment_mode", ["rolling", "blue-green"])
def test_valid_deployment_modes(deployment_mode: str) -> None:
    validate_config(
        {
            "timeout_seconds": 300,
            "services": [{"name": "api"}],
            "deployment_mode": deployment_mode,
        }
    )


@pytest.mark.parametrize(
    "deployment_mode",
    [None, "Rolling", "blue_green", "", 1, True, ["rolling"]],
)
def test_invalid_deployment_modes_are_rejected(deployment_mode: object) -> None:
    with pytest.raises(
        ValidationError,
        match=r"^deploycheck: deployment_mode ",
    ):
        validate_config(
            {
                "timeout_seconds": 300,
                "services": [{"name": "api"}],
                "deployment_mode": deployment_mode,
            }
        )


def test_explicit_null_deployment_mode_is_rejected_after_resolution() -> None:
    config = resolve_config(
        ConfigSources(
            defaults={"timeout_seconds": 300},
            file_values={
                "services": [{"name": "api"}],
                "deployment_mode": None,
            },
        )
    )

    with pytest.raises(
        ValidationError,
        match=r"^deploycheck: deployment_mode ",
    ):
        validate_config(config)


def test_timeout_must_be_in_range() -> None:
    with pytest.raises(ValidationError, match="between 1 and 3600"):
        validate_config({"timeout_seconds": 0, "services": [{"name": "api"}]})


def test_duplicate_service_names_are_rejected() -> None:
    with pytest.raises(ValidationError, match="duplicate service names: api"):
        validate_config(
            {
                "timeout_seconds": 300,
                "services": [{"name": "api"}, {"name": "api"}],
            }
        )

