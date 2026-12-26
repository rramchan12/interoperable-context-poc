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


@pytest.mark.parametrize("mode", ["rolling", "blue-green"])
def test_allowed_deployment_modes(mode: str) -> None:
    validate_config(
        {
            "timeout_seconds": 300,
            "services": [{"name": "api"}],
            "deployment_mode": mode,
        }
    )


@pytest.mark.parametrize(
    "mode",
    [None, "", "canary", "Rolling", "rolling ", 1, False, ["rolling"], {}],
)
def test_invalid_deployment_modes_are_rejected(mode: object) -> None:
    with pytest.raises(ValidationError, match="^deploycheck: deployment_mode "):
        validate_config(
            {
                "timeout_seconds": 300,
                "services": [{"name": "api"}],
                "deployment_mode": mode,
            }
        )


def test_cli_rejects_null_deployment_mode_in_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "deployment.yaml"
    path.write_text(
        "services:\n  - name: api\ndeployment_mode: null\n", encoding="utf-8"
    )

    assert run([str(path)]) == 1
    assert capsys.readouterr().out.startswith(
        "invalid: deploycheck: deployment_mode "
    )
