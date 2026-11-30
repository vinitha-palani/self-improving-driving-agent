#!/bin/zsh
set -e
cd "$(dirname "$0")"
export HF_HOME="$PWD/.model-cache"
export HF_HUB_OFFLINE=1
export MPLCONFIGDIR="${TMPDIR:-/tmp}/vlm-mpl"
exec .venv-vlm/bin/python vlm-tests/test_local_vlm.py
