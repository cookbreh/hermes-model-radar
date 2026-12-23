from __future__ import annotations

from conftest import MODELS

from radar.collect import snapshot_usage
from radar.poll_openrouter import store_models
from radar.recommend import build_recommendations


def by_kind() -> dict[str, dict]:
    return {rec["kind"]: rec for rec in build_recommendations()}


def test_asks_for_data_when_there_is_none():
    assert list(by_kind()) == ["setup"]


def test_reports_spend_cache_and_cheaper_models(hermes):
    snapshot_usage()
    store_models(MODELS)

    recs = by_kind()

    assert recs["usage"]["title"] == "Top spend model: moonshotai/kimi-k2.6"
    assert "total~$0.3090" in recs["usage"]["detail"]
    assert recs["cache"]["title"] == "Cache looking healthy"
    assert "z-ai/glm-5.3-flash ($0.070/M in)" in recs["pricing"]["detail"]
    assert "example/large" not in recs["pricing"]["detail"]
