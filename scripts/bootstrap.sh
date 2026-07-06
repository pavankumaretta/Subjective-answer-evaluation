#!/usr/bin/env bash
set -euo pipefail

python scripts/generate_dataset.py --rows 10000
python scripts/train.py
python run.py
