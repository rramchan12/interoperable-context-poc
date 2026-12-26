import importlib

import pytest


@pytest.fixture
def validation():
    return importlib.import_module("deploycheck.validation")


@pytest.fixture
def valid_config():
    return {"timeout_seconds": 300, "services": [{"name": "api"}, {"name": "worker"}]}
