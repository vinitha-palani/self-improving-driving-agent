#!/bin/zsh
set -e
cd "$(dirname "$0")"
export MPLCONFIGDIR="${TMPDIR:-/tmp}/metadrive-mpl"
exec .venv-metadrive/bin/python demos/dense_traffic.py "$@"
