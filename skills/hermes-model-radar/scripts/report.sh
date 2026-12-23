#!/usr/bin/env bash
# Run a radar command, for example: report.sh alerts
set -euo pipefail
cd "${RADAR_HOME:-$HOME/hermes-model-radar}"
source .venv/bin/activate

env_file="${HERMES_HOME:-$HOME/.hermes}/.env"
if [[ -f "$env_file" ]]; then
  set -a
  # shellcheck disable=SC1090
  source "$env_file"
  set +a
fi

radar "$@"
