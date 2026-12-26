import importlib

import pytest


def test_valid_configuration(validation, valid_config):
    validation.validate_config(valid_config)


@pytest.mark.parametrize("value", [1, 3600, 300])
def test_valid_timeout(validation, valid_config, value):
    validation.validate_config({**valid_config, "timeout_seconds": value})


@pytest.mark.parametrize(
    ("value", "message"),
    [
        (0, "timeout_seconds must be between 1 and 3600"),
        (3601, "timeout_seconds must be between 1 and 3600"),
        (-1, "timeout_seconds must be between 1 and 3600"),
        (True, "timeout_seconds must be an integer"),
        ("300", "timeout_seconds must be an integer"),
        (None, "timeout_seconds must be an integer"),
    ],
)
def test_existing_timeout_errors(validation, valid_config, value, message):
    with pytest.raises(validation.ValidationError) as error:
        validation.validate_config({**valid_config, "timeout_seconds": value})
    assert str(error.value) == message


@pytest.mark.parametrize("services", [[], None, {}, "api"])
def test_existing_services_error(validation, valid_config, services):
    with pytest.raises(validation.ValidationError) as error:
        validation.validate_config({**valid_config, "services": services})
    assert str(error.value) == "services must be a non-empty list"


@pytest.mark.parametrize("entry", [None, "api", {}, {"name": 1}])
def test_existing_entry_error(validation, valid_config, entry):
    with pytest.raises(validation.ValidationError) as error:
        validation.validate_config({**valid_config, "services": [entry]})
    assert str(error.value) == "each service must have a string name"


def test_existing_duplicate_error(validation, valid_config):
    with pytest.raises(validation.ValidationError) as error:
        validation.validate_config({
            **valid_config, "services": [{"name": "api"}, {"name": "api"}],
        })
    assert str(error.value) == "duplicate service names: api"


def test_precedence_and_falsey_values():
    module = importlib.import_module("deploycheck.config")
    for high in range(4):
        layers = [{"value": i} if i <= high else {} for i in range(4)]
        result = module.resolve_config(module.ConfigSources(*layers))
        assert result["value"] == high
    result = module.resolve_config(module.ConfigSources(
        defaults={"retries": 3, "name": "default"},
        cli={"retries": 0, "name": ""},
    ))
    assert result == {"retries": 0, "name": ""}


@pytest.mark.parametrize("invalid", [False, True])
def test_existing_cli_behavior(tmp_path, monkeypatch, capsys, invalid):
    monkeypatch.delenv("DEPLOYCHECK_TIMEOUT_SECONDS", raising=False)
    path = tmp_path / "input.yaml"
    path.write_text(
        f"timeout_seconds: {0 if invalid else 300}\nservices:\n  - name: api\n",
        encoding="utf-8",
    )
    cli = importlib.import_module("deploycheck.cli")
    assert cli.run([str(path)]) == (1 if invalid else 0)
    assert capsys.readouterr().out == (
        "invalid: timeout_seconds must be between 1 and 3600\n" if invalid else "valid\n"
    )
