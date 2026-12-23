from __future__ import annotations

import pytest

from radar.collect import snapshot_usage
from radar.config import hermes_home
from radar.db import connect


def usage(model: str):
    return connect().execute("SELECT * FROM usage_by_model WHERE model = ?", (model,)).fetchall()


def test_adds_up_all_tasks_of_a_session(hermes):
    snapshot_usage()

    [row] = usage("z-ai/glm-5.3-flash")
    assert row["input_tokens"] == 310_000 + 88_000
    assert row["api_call_count"] == 42 + 9


def test_uses_the_estimate_when_the_actual_cost_is_unknown(hermes):
    snapshot_usage()

    assert usage("z-ai/glm-5.3-flash")[0]["actual_cost_usd"] == pytest.approx(0.061 + 0.014)


def test_prefers_the_actual_cost_when_there_is_one(hermes):
    snapshot_usage()

    assert usage("deepseek/deepseek-v4-flash")[0]["actual_cost_usd"] == pytest.approx(0.045)


def test_explains_a_missing_hermes_database():
    with pytest.raises(FileNotFoundError, match="state.db not found"):
        snapshot_usage()


def test_hermes_home_defaults_to_the_home_folder(monkeypatch, tmp_path):
    monkeypatch.delenv("HERMES_HOME")
    monkeypatch.setenv("HOME", str(tmp_path))

    assert hermes_home() == tmp_path / ".hermes"
