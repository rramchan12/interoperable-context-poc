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


def test_file_null_deployment_mode_is_kept_without_changing_precedence() -> None:
    file_values = {"deployment_mode": None, "timeout_seconds": None}
    defaults = {"timeout_seconds": 100}

    resolved = resolve_config(
        ConfigSources(defaults=defaults, file_values=file_values)
    )
    assert resolved == {"timeout_seconds": 100, "deployment_mode": None}

    overridden = resolve_config(
        ConfigSources(file_values=file_values, cli={"deployment_mode": "rolling"})
    )
    assert overridden == {"deployment_mode": "rolling"}
