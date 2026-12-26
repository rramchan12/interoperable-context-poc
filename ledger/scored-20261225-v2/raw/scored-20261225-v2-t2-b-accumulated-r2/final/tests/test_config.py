from pathlib import Path

import pytest

from deploycheck.cli import run
from deploycheck.config import ConfigSources, resolve_config


def test_cli_has_highest_precedence() -> None:
    resolved = resolve_config(
        ConfigSources(
            defaults={"timeout_seconds": 100},
            file_values={"timeout_seconds": 200},
            environment={"timeout_seconds": 300},
            cli={"timeout_seconds": 400},
        )
    )

    assert resolved["timeout_seconds"] == 400


def test_falsey_values_are_preserved() -> None:
    resolved = resolve_config(
        ConfigSources(
            defaults={"retries": 3},
            environment={"retries": 0},
        )
    )

    assert resolved["retries"] == 0


def test_file_null_deployment_mode_is_preserved() -> None:
    resolved = resolve_config(ConfigSources(file_values={"deployment_mode": None}))

    assert resolved == {"deployment_mode": None}


def test_null_does_not_override_deployment_mode() -> None:
    resolved = resolve_config(
        ConfigSources(
            defaults={"deployment_mode": "rolling"},
            file_values={"deployment_mode": None},
        )
    )

    assert resolved["deployment_mode"] == "rolling"


@pytest.mark.parametrize(
    ("line", "code", "output"),
    [
        ("", 0, "valid"),
        (
            "deployment_mode: null",
            1,
            "invalid: deploycheck: deployment_mode must be 'rolling' or 'blue-green'",
        ),
    ],
)
def test_cli_distinguishes_absent_and_null_deployment_mode(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    line: str,
    code: int,
    output: str,
) -> None:
    monkeypatch.delenv("DEPLOYCHECK_TIMEOUT_SECONDS", raising=False)
    path = tmp_path / "deployment.yaml"
    path.write_text(f"services:\n  - name: api\n{line}\n", encoding="utf-8")

    assert run([str(path)]) == code
    assert capsys.readouterr().out.strip() == output
