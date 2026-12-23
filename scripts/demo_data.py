"""Create a small Hermes database with made-up usage, to try the radar without Hermes.

python scripts/demo_data.py
HERMES_HOME=demo streamlit run src/radar/dashboard.py
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

SCHEMA = """
CREATE TABLE session_model_usage (
    session_id TEXT NOT NULL,
    model TEXT NOT NULL,
    billing_provider TEXT NOT NULL DEFAULT '',
    task TEXT NOT NULL DEFAULT '',
    api_call_count INTEGER NOT NULL DEFAULT 0,
    input_tokens INTEGER NOT NULL DEFAULT 0,
    output_tokens INTEGER NOT NULL DEFAULT 0,
    cache_read_tokens INTEGER NOT NULL DEFAULT 0,
    cache_write_tokens INTEGER NOT NULL DEFAULT 0,
    reasoning_tokens INTEGER NOT NULL DEFAULT 0,
    estimated_cost_usd REAL NOT NULL DEFAULT 0,
    actual_cost_usd REAL NOT NULL DEFAULT 0,
    first_seen REAL,
    last_seen REAL,
    PRIMARY KEY (session_id, model, billing_provider, task)
);
CREATE TABLE sessions (
    id TEXT PRIMARY KEY,
    source TEXT NOT NULL,
    model TEXT,
    message_count INTEGER DEFAULT 0,
    tool_call_count INTEGER DEFAULT 0,
    input_tokens INTEGER DEFAULT 0,
    output_tokens INTEGER DEFAULT 0,
    cache_read_tokens INTEGER DEFAULT 0,
    cache_write_tokens INTEGER DEFAULT 0,
    estimated_cost_usd REAL,
    started_at REAL NOT NULL,
    ended_at REAL,
    title TEXT
);
"""

# session, model, task, calls, input, output, cache read, cache write, estimated cost, actual cost
USAGE = [
    ("s1", "z-ai/glm-5.3-flash", "", 42, 310_000, 28_000, 1_450_000, 120_000, 0.061, 0.0),
    ("s1", "z-ai/glm-5.3-flash", "web_extract", 9, 88_000, 6_000, 40_000, 10_000, 0.014, 0.0),
    ("s2", "deepseek/deepseek-v4-flash", "", 31, 240_000, 35_000, 610_000, 90_000, 0.048, 0.045),
    ("s3", "moonshotai/kimi-k2.6", "", 18, 190_000, 22_000, 85_000, 60_000, 0.152, 0.0),
    ("s4", "minimax/minimax-m2.7", "", 12, 95_000, 11_000, 30_000, 20_000, 0.037, 0.0),
]


def create_demo_database(folder: Path) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "state.db"
    path.unlink(missing_ok=True)
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    for session, model, task, calls, tin, tout, cread, cwrite, estimated, actual in USAGE:
        conn.execute(
            "INSERT INTO session_model_usage VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                *(session, model, "openrouter", task, calls, tin, tout, cread, cwrite, 0),
                *(estimated, actual, 1_790_000_000, 1_790_003_600),
            ),
        )
        conn.execute(
            "INSERT OR IGNORE INTO sessions (id, source, model, started_at) VALUES (?,?,?,?)",
            (session, "telegram", model, 1_790_000_000),
        )
    conn.commit()
    conn.close()
    return path


if __name__ == "__main__":
    print(f"Created {create_demo_database(Path(sys.argv[1] if len(sys.argv) > 1 else 'demo'))}")
