---
name: goals
description: Define how a project and its parts measure success, as numbers a script can check. Use to set, check, or tighten goals, to decide what to work on next, or when asked whether the project is getting better.
---

# Goals

A goal is a number, the command that prints it, and a limit nobody may cross. Anything
else is a wish. Goals live in `goals.json` at the repository root, so CI can hold them.

```json
{
  "goals": [
    {
      "name": "test-suite-seconds",
      "part": "ci",
      "why": "slow tests get skipped",
      "measure": "scripts/time-tests.sh",
      "runs": 3,
      "direction": "down",
      "limit": 90,
      "target": 60
    }
  ]
}
```

`measure` prints a number on its last line. `runs` takes the median (default 1). `limit`
is today's level plus noise. `target` is where you want to be.

## Set goals

1. Ask what the user of the project gets when it works. That gives one or two goals for
   the whole, then at most one per part. Seven in total is plenty.
2. For each, write the measure and run it five times. The spread decides `runs` and how
   far `limit` sits from the median. A number that swings more than the change you hope
   for cannot be a goal yet: fix the measure first.
3. Pair a goal that can be gamed with one that catches the gaming (speed with
   correctness, coverage with suite time).
4. The user approves names, directions, and targets. The rest is yours.

## Hold them

Copy `goals.py` from this skill's directory into the repository as `scripts/goals.py`,
and make CI run it as a required check on pull requests:

```bash
python3 scripts/goals.py --base origin/main
```

It exits 1 when a number crosses its limit, or when the change loosens a limit, changes
how a goal is measured, or drops a goal. It exits 2 when a goal could not be measured,
which is not a pass. CI needs the full history (`fetch-depth: 0`). It cannot see an edit inside the
script that `measure` calls, so review those by hand. Only the user overrides a failure.

## Use them

- **What next?** The goal furthest from its target, unless the user named something else.
- **After a win,** move `limit` to the new median plus noise in the same PR, so it cannot slip back.
- **At target,** stop. Pick another goal rather than polishing this one.
- **Report** as `name: before -> after (limit, target)`, from runs, never from memory.
