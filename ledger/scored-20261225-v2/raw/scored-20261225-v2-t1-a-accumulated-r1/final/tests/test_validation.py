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


def test_duplicate_names_are_reported_once_in_first_duplicate_order() -> None:
    with pytest.raises(ValidationError) as error:
        validate_config(
            {
                "timeout_seconds": 300,
                "services": [
                    {"name": "api"},
                    {"name": "worker"},
                    {"name": "worker"},
                    {"name": "api"},
                    {"name": "worker"},
                    {"name": "api"},
                ],
            }
        )

    assert str(error.value) == "duplicate service names: worker, api"


def test_service_names_are_case_sensitive() -> None:
    validate_config(
        {
            "timeout_seconds": 300,
            "services": [{"name": "api"}, {"name": "API"}],
        }
    )


def test_malformed_service_takes_precedence_over_duplicates() -> None:
    with pytest.raises(ValidationError, match="each service must have a string name"):
        validate_config(
            {
                "timeout_seconds": 300,
                "services": [
                    {"name": "api"},
                    {"name": "api"},
                    {"name": None},
                ],
            }
        )
