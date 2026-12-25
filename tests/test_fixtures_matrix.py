import itertools

import pytest

from context_poc.config import build_matrix
from context_poc.evidence import inventory
from context_poc.fixtures import capture_diff, copy_source, prepare_workspace


def test_seeded_block_matrix_and_clean_contexts(config, tmp_path):
    specs = build_matrix(config, "test")
    assert specs == build_matrix(config, "test")
    assert len({spec.run_id for spec in specs}) == 36
    for scenario, agent, condition in itertools.product(["t1", "t2"], ["a", "b"], ["none", "lean", "accumulated"]):
        assert sum((s.scenario.id, s.agent.id, s.condition.id) == (scenario, agent, condition) for s in specs) == 3
    assert all(len({(s.agent.id, s.condition.id) for s in specs[i:i + 6]}) == 6 for i in range(0, 36, 6))
    for scenario in config.scenarios:
        variants = []
        for condition in config.conditions:
            spec = next(s for s in specs if s.scenario == scenario and s.condition == condition)
            workspace = tmp_path / f"{scenario.id}-{condition.id}"
            prepare_workspace(config, spec, workspace)
            values = inventory(workspace)
            assert ("AGENTS.md" in values) == (condition.id != "none")
            values.pop("AGENTS.md", None)
            variants.append(values)
            assert not (workspace / "context-poc").exists()
            assert "deploycheck: " not in (workspace / "TASK.md").read_text()
        assert variants[0] == variants[1] == variants[2]


def test_reject_path_like_experiment_ids(config):
    for name in ("..", r"..\escape", "a/b", ""):
        with pytest.raises(ValueError, match="identifier"):
            build_matrix(config, name)


def test_snapshot_diff_keeps_added_deleted_and_modified_files(tmp_path):
    before, after = tmp_path / "before", tmp_path / "after"
    before.mkdir()
    (before / "original.txt").write_text("old\n")
    (before / "deleted.txt").write_text("delete\n")
    after.mkdir()
    copy_source(before, after)
    (after / "original.txt").write_text("new\n")
    (after / "deleted.txt").unlink()
    (after / "new-directory").mkdir()
    (after / "new-directory" / "added.txt").write_text("added\n")
    diff = tmp_path / "diff.patch"
    capture_diff(before, after, diff)
    text = diff.read_text()
    assert "-old" in text and "+new" in text
    assert "--- a/deleted.txt\n+++ /dev/null" in text
    assert "--- /dev/null\n+++ b/new-directory/added.txt" in text
