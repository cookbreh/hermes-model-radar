from __future__ import annotations

from pathlib import Path

from conftest import MODELS
from streamlit.testing.v1 import AppTest

import radar.poll_openrouter

DASHBOARD = Path(__file__).resolve().parents[1] / "src" / "radar" / "dashboard.py"


def test_dashboard_shows_the_collected_figures(hermes, monkeypatch):
    monkeypatch.setattr(radar.poll_openrouter, "fetch_models", lambda: MODELS)

    app = AppTest.from_file(str(DASHBOARD), default_timeout=30).run()

    assert not app.exception
    assert not app.error
    assert {metric.label: metric.value for metric in app.metric} == {
        "Est. cost": "$0.3090",
        "Input tokens": "923,000",
        "Output tokens": "102,000",
        "Cache-read ratio": "71%",
    }
    usage, prices = (frame.value for frame in app.dataframe)
    assert list(usage.index)[0] == "moonshotai/kimi-k2.6"
    assert "openrouter/auto" not in set(prices["Model"])
