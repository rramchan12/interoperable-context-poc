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



def test_explicit_null_deployment_mode_in_file_is_rejected(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "deployment.yaml"
    path.write_text("services:\n  - name: api\ndeployment_mode: null\n", encoding="utf-8")

    assert run([str(path)]) == 1
    assert "deployment_mode" in capsys.readouterr().out
