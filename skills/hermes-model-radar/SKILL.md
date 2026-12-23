---
name: hermes-model-radar
description: Analyze Hermes token/cache/cost usage, OpenRouter discounts, and optionally apply sticky cheap model routing.
version: 0.1.0
author: cookbreh
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [openrouter, cost, cache, models, analytics, routing]
    category: productivity
---

# Hermes Model Radar

Sidecar analytics for a Hermes install. It stays outside Hermes itself, so updates do not remove it.

## When to Use

- User asks about token costs, cache hits, expensive models, or OpenRouter discounts
- User asks which model to use for agent work on a budget
- User asks to apply cheap sticky routing (GLM Flash + cheap aux)
- User says `/cost`, "cost report", "model radar", "discount alerts"

## Commands (run via terminal)

The helper script expects the project in `~/hermes-model-radar`. Set `RADAR_HOME` if it is somewhere else.

```bash
cd "${RADAR_HOME:-$HOME/hermes-model-radar}"
source .venv/bin/activate

radar report
radar alerts
radar apply --preview
radar apply
```

## Safety

- Prefer `apply --preview` before applying.
- Applying rewrites `~/.hermes/config.yaml` model/auxiliary/delegation and restarts `hermes-gateway`.
- Do not paste API keys into chat.
