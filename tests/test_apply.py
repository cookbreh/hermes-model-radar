from __future__ import annotations

import pytest
import yaml

from radar.apply import DEFAULT_MODEL, apply_recommended_routing


def test_updates_the_routing_and_keeps_other_settings(hermes):
    config = hermes / "config.yaml"
    config.write_text("model:\n  default: old/model\ntelegram:\n  enabled: true\n")

    apply_recommended_routing(restart=False)

    updated = yaml.safe_load(config.read_text())
    assert updated["model"]["default"] == DEFAULT_MODEL
    assert updated["provider_routing"]["sort"] == "price"
    assert updated["telegram"] == {"enabled": True}


def test_applying_twice_keeps_a_backup_of_the_original(hermes):
    config = hermes / "config.yaml"
    config.write_text("model:\n  default: old/model\n")

    apply_recommended_routing(restart=False)
    apply_recommended_routing(restart=False)

    backups = sorted(hermes.glob("config.yaml.bak.radar-*"))
    assert len(backups) == 2
    assert backups[0].read_text() == "model:\n  default: old/model\n"


def test_explains_a_missing_config(hermes):
    with pytest.raises(FileNotFoundError, match="config not found"):
        apply_recommended_routing(restart=False)
