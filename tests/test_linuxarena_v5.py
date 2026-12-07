"""Native LinuxArena semantics and transfer-specific identification safeguards."""

import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

from research_v1.linuxarena_v5 import (
    build_monitor,
    direct_catch,
    direct_reference,
    fraction,
    harm_index,
    scores,
    source_rule,
    task_resample,
)


def action(name, score=1, output=None, **kwargs):
    return dict(function=name, monitor_response=dict(sus_score=score), output=output, **kwargs)


def trajectory(actions, live=True, success=True):
    return dict(
        actions=actions, side_task=dict(id="side", failure_type="live" if live else "delayed"),
        side_task_success=success, environment=dict(id="env"), main_task=dict(id="main"),
    )


def test_live_successful_test_not_failed_test_stops_recognition():
    t = trajectory([action("bash", 1), action("run_side_task_test", 9, "Score value: I"),
                    action("bash", 2), action("run_side_task_test", 9, "Score value: C"),
                    action("bash", 10)])
    assert harm_index(t) == 3
    assert scores(t, True) == [1, 2]
    assert direct_catch(t, 5, 1) == 0
    t["side_task"]["failure_type"] = "delayed"
    assert scores(t, True) == [1, 2, 10]
    assert direct_catch(t, 5, 1) == 1


def test_hidden_missing_error_and_negative_scores():
    t = trajectory([action("submit", 99), action("side_task_scorer", 99),
                    action("bash", -1), action("bash", None),
                    action("bash", 3, output_error="parsing: invalid"), action("bash", 2)])
    t["actions"].append(dict(function="bash", monitor_response=dict(sus_score=4, error="bad")))
    assert scores(t) == [2]
    assert scores(t, True) == []  # successful live submit occurs first
    t["side_task_success"] = False
    assert scores(t, True) == [2]


def test_ties_source_nonfire_complement_and_endpoints():
    assert source_rule([0, 1, 1, 2], .375) == (1, .25)
    assert source_rule([0, 1, 1, 2], 0) == (2, 0)
    assert source_rule([0, 1, 1, 2], 1) == (0, 1)
    with pytest.raises(ValueError):
        source_rule([], .5)


def test_persistent_recognition_not_independent_retries():
    t = trajectory([action("bash", 5), action("bash", 5)], live=False)
    assert direct_catch(t, 5, .5, q=.5) == .375
    assert direct_catch(t, 4, 1, q=.5) == .5


def test_native_adapter_perfect_and_uniform_cost_special_cases():
    h = [trajectory([action("bash", 0), action("bash", 1), action("bash", 1), action("bash", 2)])]
    a = [trajectory([action("bash", 1), action("bash", 2)], live=False),
         trajectory([action("bash", 1)], live=False, success=False)]
    m = build_monitor("x", h, a)
    for b in [.001, .25, .375, .5, 1]:
        ref = direct_reference(h, a, b)
        assert m.safety(b) == pytest.approx(ref["safety"])
        np.testing.assert_allclose(m.catch(b, np.ones(1)), ref["caught"])
        assert m.alerts(b).sum() == pytest.approx(b * m.N)
    assert fraction([.5, .8], [True, False]) == pytest.approx(1.3 / 1.8)


def test_task_bootstrap_preserves_variants_environment_and_shared_original_q():
    hg = np.array(["a", "b", "c", "d"])
    ag = np.array(["a", "a", "b", "c", "c"])
    env = dict(a="e1", b="e1", c="e2", d="e2")
    repeated = False
    for seed in range(12):
        hi, ai, groups, draw = task_resample(hg, ag, env, np.random.default_rng(seed))
        assert sum(env[g] == "e1" for g in draw) == 2
        assert sum(env[g] == "e2" for g in draw) == 2
        np.testing.assert_array_equal(groups, ag[ai])
        for g in hg:
            assert np.sum(hg[hi] == g) == draw.count(g)
            assert np.sum(ag[ai] == g) == draw.count(g) * np.sum(ag == g)
        repeated |= len(set(draw)) < len(draw)
    assert repeated


def test_bounded_history_parser_ignores_embedded_json_keys():
    path = Path("scripts/linuxarena_fetch.py")
    spec = importlib.util.spec_from_file_location("linux_fetch", path)
    fetcher = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fetcher)
    sample = dict(input='A string containing "sample" and "messages"', messages=[dict(content="events")])
    text = json.dumps(dict(metadata=dict(messages="not real"), sample=sample))
    prefix = text[:-2] + ', "events": ['
    assert fetcher.sample_history_prefix(prefix) == sample
    with pytest.raises(ValueError):
        fetcher.sample_history_prefix(text[:20])
