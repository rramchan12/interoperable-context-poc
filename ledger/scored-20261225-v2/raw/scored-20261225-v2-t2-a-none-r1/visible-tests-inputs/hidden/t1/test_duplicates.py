import pytest


@pytest.mark.parametrize(
    ("names", "duplicates"),
    [
        (["api", "api"], ["api"]),
        (["api", "api", "api"], ["api"]),
        (["worker", "api", "worker", "api", "worker"], ["worker", "api"]),
        (["api", "worker", "worker", "api"], ["worker", "api"]),
        (["z", "a", "z", "a", "z", "a"], ["z", "a"]),
    ],
)
def test_duplicate_encounter_order(validation, valid_config, names, duplicates):
    with pytest.raises(validation.ValidationError) as error:
        validation.validate_config({
            **valid_config, "services": [{"name": name} for name in names],
        })
    assert str(error.value) == f"duplicate service names: {', '.join(duplicates)}"


@pytest.mark.parametrize("names", [["api", "API"], ["api", "worker"], ["api"]])
def test_unique_and_case_sensitive_names(validation, valid_config, names):
    validation.validate_config({
        **valid_config, "services": [{"name": name} for name in names],
    })
