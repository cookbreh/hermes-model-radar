from __future__ import annotations

import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from .config import hermes_home
from .db import connect


def hermes_state_path() -> Path:
    return hermes_home() / "state.db"


def snapshot_usage() -> dict:
    state = hermes_state_path()
    if not state.exists():
        raise FileNotFoundError(f"Hermes state.db not found at {state}")

    now = datetime.now(UTC).isoformat()
    src = sqlite3.connect(f"file:{state}?mode=ro", uri=True)
    src.row_factory = sqlite3.Row
    dst = connect()

    # Hermes keeps one row per task and billing route. Add them up, because the
    # radar stores one row per session and model. Hermes also saves an unknown
    # actual cost as 0, so use the estimate for those rows.
    usage_rows = src.execute(
        """
        SELECT session_id, model,
               MAX(billing_provider) AS billing_provider,
               GROUP_CONCAT(DISTINCT task) AS task,
               SUM(api_call_count) AS api_call_count,
               SUM(input_tokens) AS input_tokens,
               SUM(output_tokens) AS output_tokens,
               SUM(cache_read_tokens) AS cache_read_tokens,
               SUM(cache_write_tokens) AS cache_write_tokens,
               SUM(reasoning_tokens) AS reasoning_tokens,
               SUM(estimated_cost_usd) AS estimated_cost_usd,
               SUM(COALESCE(NULLIF(actual_cost_usd, 0), estimated_cost_usd, 0)) AS actual_cost_usd,
               MIN(first_seen) AS first_seen,
               MAX(last_seen) AS last_seen
        FROM session_model_usage
        GROUP BY session_id, model
        """
    ).fetchall()

    for r in usage_rows:
        dst.execute(
            """
            INSERT OR REPLACE INTO usage_by_model VALUES (
              ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?
            )
            """,
            (
                now,
                r["session_id"],
                r["model"],
                r["billing_provider"],
                r["task"],
                r["api_call_count"],
                r["input_tokens"],
                r["output_tokens"],
                r["cache_read_tokens"],
                r["cache_write_tokens"],
                r["reasoning_tokens"],
                r["estimated_cost_usd"],
                r["actual_cost_usd"],
                r["first_seen"],
                r["last_seen"],
            ),
        )

    sessions = src.execute(
        """
        SELECT id, source, model, message_count, tool_call_count,
               input_tokens, output_tokens, cache_read_tokens, cache_write_tokens,
               estimated_cost_usd, started_at, ended_at, title
        FROM sessions
        """
    ).fetchall()

    for r in sessions:
        dst.execute(
            """
            INSERT OR REPLACE INTO sessions_snapshot VALUES (
              ?,?,?,?,?,?,?,?,?,?,?,?,?,?
            )
            """,
            (
                now,
                r["id"],
                r["source"],
                r["model"],
                r["message_count"],
                r["tool_call_count"],
                r["input_tokens"],
                r["output_tokens"],
                r["cache_read_tokens"],
                r["cache_write_tokens"],
                r["estimated_cost_usd"],
                r["started_at"],
                r["ended_at"],
                r["title"],
            ),
        )

    dst.commit()
    src.close()
    dst.close()
    return {"snapshot_at": now, "usage_rows": len(usage_rows), "sessions": len(sessions)}


def main() -> None:
    result = snapshot_usage()
    print(
        f"Collected {result['usage_rows']} usage rows, "
        f"{result['sessions']} sessions @ {result['snapshot_at']}"
    )


if __name__ == "__main__":
    main()
