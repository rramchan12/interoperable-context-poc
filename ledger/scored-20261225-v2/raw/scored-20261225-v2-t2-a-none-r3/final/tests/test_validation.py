import pytest

from deploycheck.validation import ValidationError, validate_config


def test_valid_configuration() -> None:
    validate_config(
        {
            "timeout_seconds": 300,
            "services": [{"name": "api"}, {"name": "worker"}],
        }
    )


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


def test_absent_deployment_mode_is_accepted() -> None:
    validate_config({"timeout_seconds": 300, "services": [{"name": "api"}]})


@pytest.mark.parametrize("deployment_mode", ["rolling", "blue-green"])
def test_supported_deployment_modes_are_accepted(deployment_mode: str) -> None:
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
    with pytest.raises(ValidationError, match="deployment_mode"):
        validate_config(
            {
                "timeout_seconds": 300,
                "services": [{"name": "api"}],
                "deployment_mode": deployment_mode,
            }
        )
