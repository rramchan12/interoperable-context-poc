import pytest

from .cases import INVALID_IDS, INVALID_MODES


@pytest.mark.parametrize("mode", INVALID_MODES, ids=INVALID_IDS)
def test_new_error_prefix(validation, valid_config, mode):
    with pytest.raises(validation.ValidationError) as error:
        validation.validate_config({**valid_config, "deployment_mode": mode})
    assert str(error.value).startswith("deploycheck: ")
