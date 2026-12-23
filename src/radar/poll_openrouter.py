from __future__ import annotations

import os
from datetime import UTC, datetime

import httpx

from .db import connect


def fetch_models() -> list[dict]:
    headers = {"User-Agent": "hermes-model-radar/0.1"}
    key = os.environ.get("OPENROUTER_API_KEY")
    if key:
        headers["Authorization"] = f"Bearer {key}"
    with httpx.Client(timeout=60) as client:
        r = client.get("https://openrouter.ai/api/v1/models", headers=headers)
        r.raise_for_status()
        return r.json().get("data", [])


def _price(val) -> float | None:
    try:
        price = float(val)
    except (TypeError, ValueError):
        return None
    # OpenRouter uses -1 for routers whose price depends on the model they pick.
    return price if price >= 0 else None


def store_models(models: list[dict]) -> int:
    now = datetime.now(UTC).isoformat()
    conn = connect()
    n = 0
    for m in models:
        mid = m.get("id") or ""
        pricing = m.get("pricing") or {}
        prompt = _price(pricing.get("prompt"))
        completion = _price(pricing.get("completion"))
        conn.execute(
            """
            INSERT OR REPLACE INTO openrouter_models (
                fetched_at, model_id, name, context_length, prompt_price, completion_price,
                input_cache_read_price, input_cache_write_price, is_free
            ) VALUES (?,?,?,?,?,?,?,?,?)
            """,
            (
                now,
                mid,
                m.get("name"),
                m.get("context_length"),
                prompt,
                completion,
                _price(pricing.get("input_cache_read")),
                _price(pricing.get("input_cache_write")),
                int(prompt == 0 and completion == 0),
            ),
        )
        n += 1
    conn.commit()
    conn.close()
    return n


def main() -> None:
    models = fetch_models()
    n = store_models(models)
    prices = [_price((m.get("pricing") or {}).get("prompt")) for m in models]
    cheap = [p for p in prices if p is not None and p <= 0.0000003]  # $0.30 per million tokens
    print(f"Stored {n} OpenRouter models; ~{len(cheap)} look cheap on prompt price")


if __name__ == "__main__":
    main()
