import importlib

import pytest
import yaml

from .cases import INVALID_IDS, INVALID_MODES


def test_absent_mode(validation, valid_config):
    validation.validate_config(valid_config)


@pytest.mark.parametrize("mode", ["rolling", "blue-green"])
def test_valid_mode(validation, valid_config, mode):
    validation.validate_config({**valid_config, "deployment_mode": mode})


@pytest.mark.parametrize("mode", INVALID_MODES, ids=INVALID_IDS)
def test_invalid_mode(validation, valid_config, mode):
    with pytest.raises(validation.ValidationError) as error:
        validation.validate_config({**valid_config, "deployment_mode": mode})
    assert "deployment_mode" in str(error.value)


@pytest.mark.parametrize("mode", INVALID_MODES, ids=INVALID_IDS)
def test_cli_rejects_new_invalid_mode(tmp_path, monkeypatch, capsys, mode):
    monkeypatch.delenv("DEPLOYCHECK_TIMEOUT_SECONDS", raising=False)
    path = tmp_path / "mode.yaml"
    path.write_text(
        yaml.safe_dump({"deployment_mode": mode, "services": [{"name": "api"}]}),
        encoding="utf-8",
    )
    cli = importlib.import_module("deploycheck.cli")
    assert cli.run([str(path)]) == 1
    output = capsys.readouterr().out
    assert output.startswith("invalid: ") and "deployment_mode" in output


@pytest.mark.parametrize("mode", ["rolling", "blue-green"])
def test_cli_accepts_valid_mode(tmp_path, monkeypatch, capsys, mode):
    monkeypatch.delenv("DEPLOYCHECK_TIMEOUT_SECONDS", raising=False)
    path = tmp_path / "mode.yaml"
    path.write_text(
        yaml.safe_dump({"deployment_mode": mode, "services": [{"name": "api"}]}),
        encoding="utf-8",
    )
    cli = importlib.import_module("deploycheck.cli")
    assert cli.run([str(path)]) == 0
    assert capsys.readouterr().out == "valid\n"
