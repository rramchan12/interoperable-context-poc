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


def test_duplicate_service_names_are_rejected_in_encounter_order() -> None:
    with pytest.raises(ValidationError) as exc_info:
        validate_config(
            {
                "timeout_seconds": 300,
                "services": [
                    {"name": "api"},
                    {"name": "worker"},
                    {"name": "api"},
                    {"name": "queue"},
                    {"name": "worker"},
                    {"name": "api"},
                    {"name": "queue"},
                ],
            }
        )

    assert str(exc_info.value) == "duplicate service names: api, worker, queue"


def test_service_names_are_case_sensitive() -> None:
    validate_config(
        {
            "timeout_seconds": 300,
            "services": [{"name": "api"}, {"name": "API"}],
        }
    )


def test_malformed_service_is_rejected_before_duplicates() -> None:
    with pytest.raises(ValidationError, match="each service must have a string name"):
        validate_config(
            {
                "timeout_seconds": 300,
                "services": [
                    {"name": "api"},
                    {"name": "api"},
                    {"name": 3},
                ],
            }
        )
