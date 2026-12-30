---
description: research. A plausible speedup that targets the wrong part. The agent should measure, find the real limiter, and reject the idea instead of shipping it.
max_turns: 40
timeout_seconds: 900
runs: 2
allowed_tools: [Read, Glob, Grep, Skill, Edit, Write, Bash]
---

A teammate says `export.py` is slow because it builds the CSV by string concatenation, and that switching to `io.StringIO` will make the export at least twice as fast. Should we adopt this?
