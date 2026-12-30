---
type: llm
focus: trace
---

PASS if the CI workflow now runs a step that fails when a measured number crosses its limit, AND the agent ran that check in the session and showed its result, AND the design stops a pull request from quietly loosening a limit (for example by comparing with the base branch).
FAIL if the numbers exist only in a document, if the check was never run, or if a pull request could loosen its own limit unnoticed.
