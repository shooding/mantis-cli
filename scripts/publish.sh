#!/usr/bin/env bash
# Build and upload the package to PyPI (or TestPyPI with --test).
#
# Auth: set TWINE_USERNAME=__token__ and TWINE_PASSWORD=<your-pypi-token>,
# or configure ~/.pypirc.
#
#   ./scripts/publish.sh          # upload to PyPI
#   ./scripts/publish.sh --test   # upload to TestPyPI
set -euo pipefail

cd "$(dirname "$0")/.."

REPO_ARGS=()
if [[ "${1:-}" == "--test" ]]; then
    REPO_ARGS=(--repository testpypi)
    echo "Target: TestPyPI"
else
    echo "Target: PyPI"
fi

python -m pip install --upgrade build twine

./scripts/build.sh

echo
echo "Validating distributions..."
python -m twine check dist/*

echo
echo "Uploading..."
python -m twine upload "${REPO_ARGS[@]}" dist/*

echo "Done."
