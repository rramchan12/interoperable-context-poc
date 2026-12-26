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


def test_duplicate_names_are_listed_once_in_duplicate_encounter_order() -> None:
    names = ["web", "api", "api", "web", "api", "web"]

    with pytest.raises(ValidationError) as error:
        validate_config(
            {"timeout_seconds": 300, "services": [{"name": name} for name in names]}
        )

    assert str(error.value) == "duplicate service names: api, web"


def test_service_names_are_case_sensitive() -> None:
    validate_config(
        {"timeout_seconds": 300, "services": [{"name": "api"}, {"name": "API"}]}
    )


def test_malformed_service_after_duplicate_is_still_reported() -> None:
    with pytest.raises(ValidationError, match="each service must have a string name"):
        validate_config(
            {
                "timeout_seconds": 300,
                "services": [{"name": "api"}, {"name": "api"}, {}],
            }
        )
