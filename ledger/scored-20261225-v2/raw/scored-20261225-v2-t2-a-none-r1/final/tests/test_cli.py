from pathlib import Path

import pytest

from deploycheck.cli import run


def test_explicit_null_deployment_mode_is_rejected(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    config = tmp_path / "deployment.yaml"
    config.write_text(
        "deployment_mode: null\nservices:\n  - name: api\n",
        encoding="utf-8",
    )

    assert run([str(config)]) == 1
    assert capsys.readouterr().out == (
        "invalid: deployment_mode must be 'rolling' or 'blue-green'\n"
    )
