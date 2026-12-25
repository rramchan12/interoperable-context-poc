from pathlib import Path

import pytest

from context_poc.config import load_config
from context_poc.fixtures import copy_source, verify_fixtures


@pytest.fixture(scope="session")
def config():
    root = Path(__file__).resolve().parents[1]
    result = load_config(root / "context-poc" / "config" / "experiment.json")
    verify_fixtures(result)
    return result


@pytest.fixture
def candidate_factory(config, tmp_path):
    def build(scenario_id):
        candidate = tmp_path / f"candidate-{scenario_id}"
        candidate.mkdir()
        copy_source(config.base, candidate)
        scenario = next(s for s in config.scenarios if s.id == scenario_id)
        if scenario.overlay:
            copy_source(scenario.overlay, candidate)
        return scenario, candidate
    return build
