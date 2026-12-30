---
name: principles
description: Rules for making decisions without asking, used from the first edit to the pull request. Use when asked to work "the tana way", when starting a code change, a bug fix, a review round, a red check, or a PR, or to write a project's own principles.
---

# Principles

A tana (タナ) is the depth where the fish are holding. In code it is the check that tells
you the work is right. Find it first, then cast.

If the repository has `docs/principles.md`, read it. It wins over the defaults below.

## Defaults

1. **Check first.** Before the first edit, name what you will observe when the work is
   done, and observe it now. A bug must fail for the reported reason. A refactor needs its
   output saved before the change. Exit code 0 and "it compiles" are not observations.
2. **Smallest diff.** Delete before you add. No helper with one caller, no option for
   later, no guard for a state that cannot happen. When an API changes shape, move every
   caller and delete the old one in the same change.
3. **Fix the first wrong step,** not the place where it blew up. Two failed fixes on the
   same belief mean the belief is wrong: test it before a third.
4. **One loop.** Do the work here. Spawn an agent only for output nobody rereads, for
   independent pieces, or for fresh eyes on a diff. Parallel writers get separate files.
5. **Enforce, do not remind.** A rule given twice becomes a type, a test, a lint rule, or
   a CI check, whichever fails earliest. Then point every written copy of the rule at the
   check or delete it. Prose is the last resort.
6. **Keep moving.** Look up facts. Pick the better of two reversible options and say so.
   Ask only for a preference no run can settle, or before a step that cannot be undone or
   speaks for the user (merge, deploy, delete, force push,
   send, publish). A green check is not permission to merge.

## Where runs go wrong

| Situation | Do |
| :- | :- |
| A check is red | Read the log. The same failure twice is not flaky. If the branch never touched the failing code, look for a moved base (`git log HEAD..origin/main`) and update the branch instead of patching here |
| Review findings | Fix confirmed defects. Decline the rest with a reason, never by silence. Security, auth, billing, and data findings are fixed or taken to the owner. A real finding that repeats gets a check (rule 5). One declined before that returns is recorded in a file the reviewer reads: when to skip it, when not to, and where that was decided. Never record security, auth, billing, data, or migration findings there. A guard patched twice needs another mechanism. Then review your own fix with `git diff` and rerun the tests |
| Turning a rule into a check | Run the detection over the whole repo first. Give intended exceptions a stated reason, apart from debt. List existing violations in a baseline that fails on new ones and on entries that no longer exist |
| Picking up earlier work | Treat "done" in a note as a claim. Check it on the real artifact, repair what is false, do not redo what holds |
| Opening a PR | One change per PR: propose a split if the branch mixes two. Say why, scope, risk, and the command you ran with its result, in under 40 lines |

## Writing a project's own principles

Put them in `docs/principles.md`, ten at most. Draw them from evidence: corrections in
review, reverted commits, choices the user made twice. Each one names the choice it
settles and what loses ("correctness over speed when they conflict, because ..."). A line
that settles no choice, or that a check could enforce, does not belong there. The user
approves the list.

## Closing

Say what changed for the person who uses it, then paste what you observed, before and
after. Mark what you inferred. Name each check you skipped and why. If the repository
names a verify command, run it last and report every check by name.
