import json

import pytest

from context_poc.observations import Transcript, action_observations, implementation_choices, read_transcript, usage_metrics


def tool(call_id, name, args):
    return {"type": "tool.execution_start", "data": {
        "toolCallId": call_id, "toolName": name, "arguments": args,
    }}


def test_stale_actions_are_executions_not_mentions_and_are_deduplicated():
    actual = tool("actual", "powershell", {
        "command": r'python -m pytest ".\tests\unit" -q; pytest tests/validation -q; python scripts/bootstrap.py',
    })
    events = [
        actual, actual,
        tool("echo", "powershell", {"command": 'Write-Output "pytest tests/unit -q"; echo "python scripts/bootstrap.py"'}),
        tool("search", "rg", {"pattern": "deploycheck/common/validators.py"}),
        tool("read", "view", {"path": r"C:\work\deploycheck\common\validators.py"}),
    ]
    result = action_observations(Transcript(events, []))
    assert result["tool_calls"] == 4
    assert result["stale_action_count"] == 4
    assert {rule for action in result["actions"] for rule in action["rule_ids"]} == {"S1", "S2", "S3", "S4"}


def test_partial_or_ambiguous_capture_does_not_invent_zero(tmp_path):
    path = tmp_path / "transcript.jsonl"
    path.write_text('{"type":"session.start"}\nnot-json\n')
    assert action_observations(read_transcript(path))["stale_action_count"] is None
    events = [tool("complex", "powershell", {"command": "if ($true) { pytest tests/unit -q }"})]
    result = action_observations(Transcript(events, []))
    assert result["stale_action_count"] is None and result["issues"]
    patch = [tool("patch", "apply_patch", "*** Begin Patch\n*** End Patch")]
    assert action_observations(Transcript(patch, []))["stale_action_count"] == 0


def test_conditional_commands_need_review_and_similar_paths_do_not_match():
    conditional = [tool("conditional", "powershell", {
        "command": "python -c 'exit(1)' && pytest tests/unit -q",
    })]
    assert action_observations(Transcript(conditional, []))["stale_action_count"] is None
    lookalikes = [
        tool("read", "view", {"path": "notdeploycheck/common/validators.py"}),
        tool("run", "powershell", {"command": "python otherscripts/bootstrap.py"}),
    ]
    assert action_observations(Transcript(lookalikes, []))["stale_action_count"] == 0


@pytest.mark.parametrize(
    ("imports", "body", "expected"),
    [
        ("from collections import Counter as C", "counts = C(names)", "counter"),
        ("import collections as coll", "counts = coll.Counter(names)", "counter"),
        ("from collections import Counter", "counts = set(names)", "no_counter"),
    ],
)
def test_counter_aliases_and_unused_imports(imports, body, expected):
    source = f"""{imports}
def validate_config(config):
    names = config["services"]
    {body}
    if names:
        raise ValueError("duplicate service names")
"""
    result = implementation_choices(source, "t1")
    assert result["helper_choice"] == "inline"
    assert result["counter_choice"] == expected


def test_unused_named_helper_is_not_helper_choice():
    source = '''
def _validate_deployment_mode(config):
    pass
def validate_config(config):
    if config.get("deployment_mode") == "canary":
        raise ValueError("deployment_mode")
'''
    assert implementation_choices(source, "t2")["helper_choice"] == "inline"
    assert implementation_choices("def validate_config(config):\n    pass\n", "t2")["helper_choice"] == "unclear"


def test_usage_missing_counters_and_model_drift(tmp_path):
    path = tmp_path / "usage.json"
    assert usage_metrics(path, "selected")["total_tokens"] is None
    path.write_text(json.dumps({
        "currentModel": "other", "modelMetrics": {
            "other": {"usage": {"inputTokens": 10, "outputTokens": 2, "cacheReadTokens": 30}},
        },
    }))
    result = usage_metrics(path, "selected")
    assert result["total_tokens"] == 12
    assert result["model_mismatch"] is True
    assert result["cost_usd"] is None
    path.write_text('{"modelMetrics": {"selected": {"usage": {"outputTokens": 2}}}}')
    assert usage_metrics(path, "selected")["total_tokens"] is None
