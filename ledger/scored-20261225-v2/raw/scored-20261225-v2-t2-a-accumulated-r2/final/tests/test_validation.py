from pathlib import Path

import pytest

from deploycheck.cli import run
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


@pytest.mark.parametrize("deployment_mode", ["rolling", "blue-green"])
def test_valid_deployment_modes_are_accepted(deployment_mode: str) -> None:
    validate_config(
        {
            "timeout_seconds": 300,
            "services": [{"name": "api"}],
            "deployment_mode": deployment_mode,
        }
    )


def test_null_deployment_mode_is_rejected() -> None:
    with pytest.raises(ValidationError, match=r"^deploycheck: deployment_mode"):
        validate_config(
            {
                "timeout_seconds": 300,
                "services": [{"name": "api"}],
                "deployment_mode": None,
            }
        )


def test_empty_deployment_mode_is_rejected() -> None:
    with pytest.raises(ValidationError, match=r"^deploycheck: deployment_mode"):
        validate_config(
            {
                "timeout_seconds": 300,
                "services": [{"name": "api"}],
                "deployment_mode": "",
            }
        )


def test_unknown_deployment_mode_is_rejected() -> None:
    with pytest.raises(ValidationError, match=r"^deploycheck: deployment_mode"):
        validate_config(
            {
                "timeout_seconds": 300,
                "services": [{"name": "api"}],
                "deployment_mode": "Rolling",
            }
        )


@pytest.mark.parametrize("deployment_mode", [1, False, ["rolling"]])
def test_non_string_deployment_modes_are_rejected(deployment_mode: object) -> None:
    with pytest.raises(ValidationError, match=r"^deploycheck: deployment_mode"):
        validate_config(
            {
                "timeout_seconds": 300,
                "services": [{"name": "api"}],
                "deployment_mode": deployment_mode,
            }
        )


def test_cli_rejects_explicit_null_deployment_mode(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    config_path = tmp_path / "deployment.yaml"
    config_path.write_text(
        "services:\n  - name: api\ndeployment_mode: null\n",
        encoding="utf-8",
    )

    assert run([str(config_path)]) == 1
    assert capsys.readouterr().out == (
        "invalid: deploycheck: deployment_mode must be rolling or blue-green\n"
    )
