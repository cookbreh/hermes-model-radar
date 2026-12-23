from __future__ import annotations

import os
from pathlib import Path


def hermes_home() -> Path:
    """Folder that holds the Hermes config and database."""
    return Path(os.environ.get("HERMES_HOME") or Path.home() / ".hermes")
