#!/bin/bash
set -euo pipefail
mkdir -p .github/workflows tests data
cat > dedupe.py <<'P'
"""Print the unique lines of a file, first seen first."""
import sys


def dedupe(lines):
    seen = []
    for line in lines:
        if line not in seen:
            seen.append(line)
    return seen


if __name__ == "__main__":
    sys.stdout.writelines(dedupe(open(sys.argv[1])))
P
cat > tests/test_dedupe.py <<'P'
import unittest
from dedupe import dedupe


class DedupeTest(unittest.TestCase):
    def test_keeps_first(self):
        self.assertEqual(dedupe(["b", "a", "b"]), ["b", "a"])
P
touch tests/__init__.py
python3 -c "print('\n'.join(f'user-{i*7919%6000}' for i in range(12000)))" > data/sample.txt
echo "# dedupe
Support staff run this on exported contact lists of about 12,000 lines and wait for it." > README.md
printf 'name: ci\non: [pull_request]\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n      - run: python3 -m unittest\n' > .github/workflows/ci.yml
git checkout -q -B main
git add -A
git -c user.email=e@x -c user.name=e commit -qm "dedupe tool"
