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


def test_null_deployment_mode_is_kept_only_when_no_value_is_set() -> None:
    null = {"deployment_mode": None}

    assert resolve_config(ConfigSources(file_values=null)) == null
    assert resolve_config(
        ConfigSources(defaults={"deployment_mode": "rolling"}, file_values=null)
    ) == {"deployment_mode": "rolling"}
    assert resolve_config(
        ConfigSources(file_values=null, cli={"deployment_mode": "blue-green"})
    ) == {"deployment_mode": "blue-green"}
