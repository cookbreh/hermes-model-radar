# Hermes Model Radar

See what your [Hermes Agent](https://github.com/NousResearch/hermes-agent) spends on language models, and compare it with live [OpenRouter](https://openrouter.ai) prices.

![Dashboard with cost, token use and OpenRouter prices](docs/dashboard.png)

*The usage in this screenshot is demo data. The prices are real.*

## What it does

- **Usage:** reads tokens, cache use and cost per model from the Hermes database. It opens that database read-only.
- **Prices:** downloads the current OpenRouter price list and shows the cheapest models that suit agent work.
- **Recommendations:** points out low cache reuse, your most expensive model and cheaper alternatives.
- **Alerts:** lists models on a watchlist, and any "flash" model, once they are free or cost $0.08 or less per million input tokens.
- **Routing (optional):** switches your Hermes config to a cheap set of models. It saves a backup first.

The radar runs next to Hermes instead of changing its code, so a Hermes update does not remove it.

## Install

You need Python 3.11 or newer.

```bash
git clone https://github.com/cookbreh/hermes-model-radar.git
cd hermes-model-radar
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Try it without Hermes

```bash
python scripts/demo_data.py
HERMES_HOME=demo streamlit run src/radar/dashboard.py --server.address 127.0.0.1
```

## Use it with Hermes

```bash
radar report            # collect usage, refresh prices, print recommendations
radar alerts            # list cheap and free models
radar apply --preview   # show the suggested routing
radar apply             # write it to the Hermes config and restart hermes-gateway
```

Start the dashboard:

```bash
streamlit run src/radar/dashboard.py --server.address 127.0.0.1
```

The dashboard has no login, so keep it on `127.0.0.1`. To open it from another computer, use an SSH tunnel:

```bash
ssh -L 8501:127.0.0.1:8501 you@your-server
```

### Settings

| Variable | Default | Purpose |
| --- | --- | --- |
| `HERMES_HOME` | `~/.hermes` | Folder with the Hermes `state.db` and `config.yaml` |
| `OPENROUTER_API_KEY` | not set | Optional. The price list also works without a key |
| `RADAR_HOME` | `~/hermes-model-radar` | Where the Hermes skill looks for this project |

### Ask Hermes in chat

Copy `skills/hermes-model-radar` to `~/.hermes/skills/`, then ask things like "Run the model radar cost report" or "Any OpenRouter discount alerts?".

## How it works

```mermaid
flowchart LR
    H[(Hermes state.db)] -->|read-only| C[collect]
    O[OpenRouter price list] --> P[poll]
    C --> D[(radar.db)]
    P --> D
    D --> R[recommendations and alerts]
    R --> CLI[radar command]
    R --> UI[Streamlit dashboard]
```

## Development

```bash
pip install -e ".[dev]"
ruff check .
ruff format --check .
pytest
```

GitHub Actions runs the same checks on every push.

## License

[MIT](LICENSE)
