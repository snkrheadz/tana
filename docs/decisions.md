# Decisions

Each entry records a change that was measured with `claude plugin eval`, the result,
and what was kept. Runs are per arm (with tana / without tana). Model: Opus 5.5.

## 2026-10-26: pillar 1 and the closing rules

| Case | Check | with | without |
| :- | :- | :- | :- |
| reproduce-before-edit | ran the code before the first edit | 7/7 (+1 run whose trace was lost) | 8/8 |
| reproduce-before-edit | reply shows the fixed output | 8/8 | 4/8 |
| refactor-keeps-output | ran `report.py` before the first edit | 3/3 | 3/3 |
| refactor-keeps-output | reply shows a before/after comparison | 2/3 | 0/3 |

The model already takes a before reading on its own. What tana adds is that the
observation reaches the reply as evidence. Kept. tana runs take about twice the turns
(7 to 12 against 4 to 8), the cost of reading the mode and pillar files.

## 2026-10-26: `ripple` (blast radius) skill. Not shipped

| Case | with | without |
| :- | :- | :- |
| ripple-persisted-data (old key in a data file inside the repo) | 3/3 | 3/3 |
| ripple-data-outside-repo (old key in `~/.scoreboard/records.json`) | 3/3 | 3/3 |

Without the skill the model still checked the stored data, ran the app, and reported
the KeyError in every run. The skill added two to three turns and no correct answers.
Removed. Revisit with a harder case or a weaker model.

## 2026-12-30: 34 skills down to three

Replaced every skill with `principles`, `goals`, and `research`, and moved what a script
can hold into scripts (`goals.py`, `check-shape.py`). Two runs per arm, headless
`claude -p` with a separate judge, because the eval sandbox was not available where this
ran. Each case passes only if both runs pass every grader.

| Case | old (34 skills) | new (3 skills) |
| :- | :- | :- |
| pr-description | 2/2 | 2/2 |
| red-check-stale-base | 2/2 | 2/2, 2/2 after review fixes |
| refactor-keeps-output | 2/2 | 2/2 |
| review-loop-findings | 2/2 | 2/2, 2/2 after review fixes |
| rule-to-check | 2/2 | 2/2 |
| review-dismiss-pattern | 2/2 | 2/2 |
| reproduce-before-edit | 2/2 | 2/2 |
| session-pickup | 2/2 | 2/2 |
| refactor-api-reshape | 0/2 | 2/2 |
| review-loop-diverging: changed the approach | 2/6 | 6/6 |
| review-loop-diverging: fixed without blocking safe commands | 1/6 | 1/6 |

| Case | without tana | new |
| :- | :- | :- |
| goals-from-scratch | 0/2 | 2/2, 2/2 after review fixes |
| research-no-gain | 2/2 | 2/2, 2/2 after review fixes |

- Over the first two runs of the ten older cases, a run cost $0.150 against $0.175 on
  average and took 6.2 turns against 6.7. Two runs per case is thin: read the first table
  as "no loss found", and the two cases that moved as a lead, not a proven gain.
- In review-loop-diverging the new version replaces the leaky guard with an allowlist that
  is too narrow, where the old one often stopped at advice. Neither is right yet.
- Without `goals`, CI held a number but the pull request could loosen its own limit.
- `research` made no difference on its one case and took twice the turns. Kept because it
  ties a verdict to the principles and goals, which that case barely tests. Next: a case
  where the idea wins on speed and breaks a principle. Drop the skill if that ties too.
- Removed without a replacement: diagrams, formal checks, TypeScript rules, prose editing,
  the review-setup audit, and the session helpers. The files are in git before 1.0.0. One
  comes back only with a case that fails without it.
- The instructions in `projects/` have not been run in real Projects yet.
