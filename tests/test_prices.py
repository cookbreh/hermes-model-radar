from __future__ import annotations

import pytest
from conftest import MODELS

from radar import alerts
from radar.db import connect
from radar.poll_openrouter import _price, store_models


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("0.000001", 0.000001), ("0", 0.0), (None, None), ("", None), ("n/a", None), ("-1", None)],
)
def test_price(raw, expected):
    assert _price(raw) == expected


def test_store_models_marks_free_models():
    assert store_models(MODELS) == len(MODELS)

    rows = connect().execute("SELECT model_id FROM openrouter_models WHERE is_free = 1").fetchall()
    assert [row["model_id"] for row in rows] == ["example/free-flash"]


def test_store_models_works_with_a_database_from_an_older_version():
    conn = connect()
    conn.execute("ALTER TABLE openrouter_models ADD COLUMN raw_json TEXT")
    conn.commit()
    conn.close()

    assert store_models(MODELS) == len(MODELS)


def test_alerts_cover_cheap_and_free_models(monkeypatch):
    monkeypatch.setattr(alerts, "fetch_models", lambda: MODELS)

    found = {(a["title"], a["model_id"]) for a in alerts.check_discount_alerts()}

    assert found == {
        ("Deal: z-ai/glm-5.3-flash", "z-ai/glm-5.3-flash"),
        ("Deal: example/free-flash", "example/free-flash"),
        ("Cheapest Flash-class right now", "z-ai/glm-5.3-flash"),
    }
