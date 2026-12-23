from __future__ import annotations

import sys
from pathlib import Path

import pytest

import radar.db

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from demo_data import create_demo_database  # noqa: E402


def model(model_id: str, prompt: str | None, completion: str | None = "0.0000004") -> dict:
    """A model entry in the shape that the OpenRouter API returns."""
    return {
        "id": model_id,
        "name": model_id,
        "context_length": 128_000,
        "pricing": {"prompt": prompt, "completion": completion},
    }


MODELS = [
    model("z-ai/glm-5.3-flash", "0.00000007"),
    model("deepseek/deepseek-v4-flash", "0.0000001"),
    model("example/large", "0.000003", "0.000015"),
    model("example/free-flash", "0", "0"),
    model("openrouter/auto", "-1", "-1"),
    model("example/no-price", None, None),
]


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    """Give every test its own radar database and Hermes folder."""
    monkeypatch.setattr(radar.db, "DEFAULT_DB", tmp_path / "radar.db")
    monkeypatch.setenv("HERMES_HOME", str(tmp_path / "hermes"))


@pytest.fixture
def hermes(tmp_path) -> Path:
    home = tmp_path / "hermes"
    create_demo_database(home)
    return home
