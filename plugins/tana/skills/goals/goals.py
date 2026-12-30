"""Hold a repository to the numbers in goals.json.

Usage: python3 goals.py [--file goals.json] [--base REF]
Runs each goal's `measure` command (last output line is the number, median of `runs`).
--base also refuses a change that loosens, re-measures, or drops a goal that existed where
this branch left REF.
Exit 0 = all hold, 1 = a goal is broken or weakened, 2 = something could not be checked.
"""
import argparse
import json
import math
import statistics
import subprocess
import sys

TIMEOUT = 900


def parse(text, where):
    goals = {}
    for g in json.loads(text)["goals"]:
        name = g["name"]
        if name in goals:
            raise ValueError(f"{where}: goal {name} is listed twice")
        if g["direction"] not in ("up", "down"):
            raise ValueError(f"{where}: {name}: direction must be up or down")
        for key in ("limit", "target"):
            if type(g[key]) not in (int, float) or not math.isfinite(g[key]):
                raise ValueError(f"{where}: {name}: {key} must be a number")
        if type(g.get("runs", 1)) is not int or g.get("runs", 1) < 1:
            raise ValueError(f"{where}: {name}: runs must be a whole number above 0")
        if not isinstance(g["measure"], str) or not g["measure"].strip():
            raise ValueError(f"{where}: {name}: measure must be a command")
        goals[name] = g
    if not goals:
        raise ValueError(f"{where}: no goals")
    return goals


def crosses(value, limit, direction):
    return value > limit if direction == "down" else value < limit


def measure(goal):
    values = []
    for _ in range(goal.get("runs", 1)):
        r = subprocess.run(goal["measure"], shell=True, capture_output=True, text=True, timeout=TIMEOUT)
        if r.returncode:
            raise ValueError(f"exit {r.returncode}: {r.stderr.strip()[-200:]}")
        lines = r.stdout.strip().splitlines()
        value = float(lines[-1]) if lines else math.nan
        if not math.isfinite(value):
            raise ValueError("printed no number")
        values.append(value)
    return statistics.median(values)


def weakened(old, new):
    for name, was in old.items():
        now = new.get(name)
        if now is None:
            yield f"{name}: dropped"
            continue
        for key in ("measure", "direction"):
            if now[key] != was[key]:
                yield f"{name}: {key} changed"
        if now.get("runs", 1) != was.get("runs", 1):
            yield f"{name}: runs changed"
        if crosses(now["limit"], was["limit"], was["direction"]):
            yield f"{name}: limit loosened {was['limit']} -> {now['limit']}"


def base_goals(ref, path):
    git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True)
    if git("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}").returncode:
        raise ValueError(f"base {ref} not found: fetch it first")
    fork = git("merge-base", ref, "HEAD").stdout.strip()
    if not fork:
        raise ValueError(f"no common commit with {ref}: fetch the full history")
    if not git("ls-tree", "--name-only", fork, "--", path).stdout.strip():
        return {}
    shown = git("show", f"{fork}:./{path}")
    if shown.returncode:
        raise ValueError(shown.stderr.strip())
    return parse(shown.stdout, f"{ref}:{path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default="goals.json")
    ap.add_argument("--base")
    args = ap.parse_args()
    try:
        old = base_goals(args.base, args.file) if args.base else {}
        try:
            text = open(args.file, encoding="utf-8").read()
        except FileNotFoundError:
            if not old:
                raise
            text = None
        goals = parse(text, args.file) if text is not None else {}
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"ERROR {type(e).__name__}: {e}")
        return 2
    broken = unknown = False
    for line in weakened(old, goals):
        print(f"FAIL  {line}")
        broken = True
    for name, g in goals.items():
        try:
            value = measure(g)
        except (ValueError, subprocess.TimeoutExpired) as e:
            print(f"ERROR {name}: {e}")
            unknown = True
            continue
        bad = crosses(value, g["limit"], g["direction"])
        broken |= bad
        print(f"{'FAIL ' if bad else 'PASS '} {name}: {value:.15g} (limit {g['limit']}, target {g['target']})")
    return 1 if broken else 2 if unknown else 0


if __name__ == "__main__":
    sys.exit(main())
