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


def test_explicit_null_deployment_mode_is_preserved_from_file() -> None:
    resolved = resolve_config(
        ConfigSources(file_values={"deployment_mode": None})
    )

    assert "deployment_mode" in resolved
    assert resolved["deployment_mode"] is None


def test_other_explicit_null_file_values_remain_undefined() -> None:
    resolved = resolve_config(
        ConfigSources(
            defaults={"timeout_seconds": 300},
            file_values={"timeout_seconds": None},
        )
    )

    assert resolved["timeout_seconds"] == 300
