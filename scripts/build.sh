#!/usr/bin/env bash
# Build sdist and wheel into dist/.
set -euo pipefail

cd "$(dirname "$0")/.."

rm -rf dist build ./*.egg-info
python -m pip install --upgrade build
python -m build

echo
echo "Built artifacts:"
ls -1 dist
