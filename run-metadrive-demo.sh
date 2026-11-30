#!/bin/zsh
set -e
cd "$(dirname "$0")"
export MPLCONFIGDIR="${TMPDIR:-/tmp}/metadrive-mpl"
exec .venv-metadrive/bin/python -m metadrive.examples.drive_in_single_agent_env "$@"
