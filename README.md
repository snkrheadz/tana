# tana

![tana: Find the depth before you cast.](docs/tana.png)

> Find the depth before you cast.

A tana is the depth where the fish are holding. An angler who skips finding it can cast all day and catch nothing.
In code, the depth is the check that tells you a change is right. tana is a working style for Claude Code: find the check first, then make the change. It is three skills and very little prose. What a script can hold, a script holds.

## The three skills

| Skill | Question it answers |
| :- | :- |
| `/tana:principles` | How do we decide? Default rules from the first edit to the PR, and how to write a project's own in `docs/principles.md` |
| `/tana:goals` | Are we getting better? Success as numbers in `goals.json`, held by `goals.py` in CI, so a change cannot cross a limit or loosen it |
| `/tana:research` | Is this worth doing? Test an idea against the principles and goals by running it, then adopt, reject, or ask |

Claude loads each one when it fits, or you call it by name. Ask Claude to work "the tana way" to start with `principles`.

## Install

```
/plugin marketplace add snkrheadz/tana
/plugin install tana@tana
```

### Cloud sessions (claude.ai/code)

The [docs](https://code.claude.com/docs/en/claude-projects) say that threads in a Project load the plugins enabled on your claude.ai account (not tried with tana yet). The route that has been tried: the cloud environment's setup script places tana in `~/.claude/skills/tana`, and it loads as a skills-dir plugin (confirmed 2026-10-26). The environment's network must allow `raw.githubusercontent.com`.

```bash
#!/bin/bash
D="$HOME/.claude/skills/tana"
B=https://raw.githubusercontent.com/snkrheadz/tana/main/plugins/tana
mkdir -p "$D"
curl -fsSL "$B/FILES" | while read -r f; do
mkdir -p "$D/$(dirname "$f")"
curl -fsSL "$B/$f" -o "$D/$f" || echo "tana: failed $f"
done
echo "tana: $(find "$D" -type f | wc -l) files"
exit 0
```

The script reads the list of distributed files from `plugins/tana/FILES`. After adding a file, regenerate the list with `scripts/update-files.sh` (CI catches a stale list). The environment rebuilds its cache about every 7 days and fetches the latest version then.

## Three Projects that work together

[`projects/`](projects/) holds the instructions for three Claude Projects on one repository.

```mermaid
flowchart LR
  you([You]) <--> C[Coordinator]
  C -- ORDER --> F[Feature]
  C -- ORDER --> P[Performance]
  F -- RESULT --> C
  P -- RESULT --> C
  F -- draft PR --> CI{{CI: tests and goals.py}}
  P -- "draft PR, tighter limit" --> CI
```

| Project | Does | Writes | Never |
| :- | :- | :- | :- |
| Coordinator | Direction, priorities, closing orders | principles, decisions, goals and targets | Product code |
| Feature | New and changed behavior | Code and tests | `goals.json` |
| Performance | Same behavior, better numbers | Code, and `limit` in the tighter direction | Behavior, or how a goal is measured |

They stay light because the state is in the repository (PRs, issues, `goals.json`), not in the messages: one message opens an order, one reports the result, and each carries links instead of contents.

To set it up:

1. Create the three Projects at claude.ai/code on the same repository. Paste the matching file into each one's project instructions and fill in the names in `<...>`.
2. Leave "Let this project and other projects message each other" on (Project settings > General). On Team and Enterprise plans an Owner first turns on messages between projects. Without it, the instructions fall back to GitHub issues labelled `feature` and `performance`.
3. In the Coordinator, run `/tana:goals` and approve the goals. Make the tests and `goals.py` required checks. Do this before the first order: the checks, not the instructions, are what keeps the Projects from undoing each other's work.

Each thread is a full session and counts toward your usage, so start with one open order per Project.

## Layout

```
plugins/tana/
├── skills/principles/   # SKILL.md
├── skills/goals/        # SKILL.md, goals.py (copied into a repository and run by its CI)
├── skills/research/     # SKILL.md, references/config-retest.md
└── evals/               # cases run with claude plugin eval
projects/                # instructions for the Coordinator, Feature, and Performance Projects
docs/decisions.md        # what was measured, and what was kept or dropped
scripts/
├── update-files.sh      # regenerate plugins/tana/FILES (--check detects a stale list)
├── check-shape.py       # three skills, size limits, links that resolve
└── check-terms.py       # check that banned words stay out
tests/                   # tests for the scripts that skills ship
```

CI (`.github/workflows/check.yml`) runs the three checks and the tests on every push and PR.

## Evals

```bash
cd plugins/tana
claude plugin eval . --scaffold --allow-tools Edit "Bash(python3 *)" --disallow-tools Write
```

Each case runs several times, with and without tana. When changing a rule, change one thing at a time and see which case results move. Record what was measured, and whether it was kept or dropped, in `docs/decisions.md`.

The review and PR cases (`review-*`, `red-check-*`, `pr-description`, and so on) create files, use git, and have graders that read the trace, so run them separately. Only one `--case` takes effect, so run them one case at a time. The default judge model (haiku) sometimes failed correct runs on long traces, so judge with sonnet (about $1.2 per run, against about $0.25 with haiku).

```bash
claude plugin eval . --case 'review-*' --scaffold --allow-tools Edit Write Bash --judge-model sonnet
```

## License

MIT
