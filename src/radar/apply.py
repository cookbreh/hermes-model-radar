from __future__ import annotations

import subprocess
from datetime import datetime
from pathlib import Path

import yaml

from .config import hermes_home

DEFAULT_MODEL = "z-ai/glm-5.3-flash"
ALT_CHEAP = "deepseek/deepseek-v4-flash"
AUX_CHEAP = "deepseek/deepseek-v4-flash"


def hermes_config_path() -> Path:
    return hermes_home() / "config.yaml"


def preview_routing() -> str:
    data = {
        "model": {
            "default": DEFAULT_MODEL,
            "provider": "openrouter",
            "base_url": "https://openrouter.ai/api/v1",
        },
        "provider_routing": {"sort": "price"},
        "auxiliary": {
            "web_extract": {"provider": "openrouter", "model": AUX_CHEAP},
            "vision": {"provider": "openrouter", "model": AUX_CHEAP},
        },
        "delegation": {"model": ALT_CHEAP},
        "notes": "Sticky main model; cheap aux/subagents; avoid mid-task switches (cache).",
    }
    return yaml.safe_dump(data, sort_keys=False)


def apply_recommended_routing(restart: bool = True) -> str:
    path = hermes_config_path()
    if not path.exists():
        raise FileNotFoundError(f"Hermes config not found at {path}")

    original = path.read_text()
    cfg = yaml.safe_load(original) or {}
    # One backup per run, so applying twice never overwrites the original config.
    backup = path.with_name(f"{path.name}.bak.radar-{datetime.now():%Y%m%d-%H%M%S-%f}")
    backup.write_text(original)

    cfg["model"] = {
        "default": DEFAULT_MODEL,
        "provider": "openrouter",
        "base_url": "https://openrouter.ai/api/v1",
    }
    routing = cfg.get("provider_routing") or {}
    routing["sort"] = "price"
    cfg["provider_routing"] = routing

    aux = cfg.get("auxiliary") or {}
    for key in ("web_extract", "vision"):
        aux[key] = {"provider": "openrouter", "model": AUX_CHEAP}
    cfg["auxiliary"] = aux

    delegation = cfg.get("delegation") or {}
    delegation["model"] = ALT_CHEAP
    cfg["delegation"] = delegation

    path.write_text(yaml.safe_dump(cfg, sort_keys=False))

    msg = (
        f"Updated {path} (backup {backup.name}). Main={DEFAULT_MODEL}, aux/delegation={AUX_CHEAP}."
    )
    if restart:
        subprocess.run(["systemctl", "restart", "hermes-gateway"], check=False)
        msg += " Restarted hermes-gateway."
    return msg


def main() -> None:
    print(preview_routing())
    print(apply_recommended_routing(restart=True))


if __name__ == "__main__":
    main()
