#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export MPLCONFIGDIR=/private/tmp/metadrive-mpl
PY=".venv-metadrive/bin/python"
"$PY" dataset_pipeline/generate.py --pilot
"$PY" dataset_pipeline/validate.py datasets/pedestrian_pilot
"$PY" dataset_pipeline/generate.py
"$PY" dataset_pipeline/validate.py datasets/pedestrian_v1
"$PY" dataset_pipeline/analyze.py
