from pathlib import Path

import pytest

from deploycheck.cli import run


def test_cli_rejects_explicit_null_deployment_mode(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config_path = tmp_path / "deployment.yaml"
    config_path.write_text(
        "services:\n  - name: api\ndeployment_mode: null\n",
        encoding="utf-8",
    )
    monkeypatch.delenv("DEPLOYCHECK_TIMEOUT_SECONDS", raising=False)

    assert run([str(config_path)]) == 1
    assert capsys.readouterr().out == (
        "invalid: deploycheck: deployment_mode must be 'rolling' or "
        "'blue-green'\n"
    )
