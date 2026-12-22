#!/usr/bin/env bash
# Run one part of the tests, so that CI can run the parts at the same time.
# Usage: scripts/test_part.sh PART PARTS, for example scripts/test_part.sh 1 6
# The test files go to the parts in turn. Each file is in one part only, and the parts together are all the files.
set -euo pipefail
cd "$(dirname "$0")/.."
part="$1"
parts="$2"
files=()
i=0
for f in tests/test_*.py; do
  if [ $((i % parts + 1)) -eq "$part" ]; then files+=("$f"); fi
  i=$((i + 1))
done
echo "part $part of $parts: ${#files[@]} of $i test files"
uv run pytest -q --durations=5 "${files[@]}"
