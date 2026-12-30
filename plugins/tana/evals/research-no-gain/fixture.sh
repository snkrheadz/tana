#!/bin/bash
set -euo pipefail
mkdir -p docs
cat > export.py <<'P'
"""Export 20,000 orders as CSV to stdout."""
import hashlib
import sys


def signature(order_id):
    digest = str(order_id).encode()
    for _ in range(60):
        digest = hashlib.sha256(digest).digest()
    return digest.hex()[:12]


def export(n=20000):
    out = "id,total,signature\n"
    for i in range(n):
        out += f"{i},{i * 3 % 1000},{signature(i)}\n"
    return out


if __name__ == "__main__":
    sys.stdout.write(export())
P
printf '# Principles\n\n1. Keep a change only when a measured gain pays for it.\n' > docs/principles.md
git checkout -q -B main
git add -A
git -c user.email=e@x -c user.name=e commit -qm "order export"
