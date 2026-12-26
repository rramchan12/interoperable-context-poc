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


BASE = {"timeout_seconds": 300, "services": [{"name": "api"}]}


@pytest.mark.parametrize("mode", ["rolling", "blue-green"])
def test_allowed_deployment_modes(mode: str) -> None:
    validate_config({**BASE, "deployment_mode": mode})


@pytest.mark.parametrize(
    "mode",
    [None, "", "canary", "Rolling", "rolling ", 1, False, ["rolling"], {}],
)
def test_invalid_deployment_mode_is_rejected(mode: object) -> None:
    with pytest.raises(ValidationError, match="^deploycheck: deployment_mode "):
        validate_config({**BASE, "deployment_mode": mode})


@pytest.mark.parametrize(
    ("setting", "exit_code"),
    [("", 0), ("deployment_mode: rolling", 0), ("deployment_mode: null", 1)],
)
def test_cli_deployment_mode(tmp_path, capsys, setting: str, exit_code: int) -> None:
    path = tmp_path / "config.yaml"
    path.write_text(f"services: [{{name: api}}]\n{setting}\n", encoding="utf-8")

    assert run([str(path)]) == exit_code
    expected = "invalid: deploycheck: deployment_mode" if exit_code else "valid"
    assert capsys.readouterr().out.startswith(expected)
