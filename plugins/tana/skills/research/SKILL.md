---
name: research
description: Test a new request, idea, tool, or claimed speedup against the project's principles and goals by running it, and return adopt, reject, or ask. Use before building something whose value is unproven, to compare options, to trust a measurement, or to retest a Claude Code setup.
---

# Research

The deliverable is a verdict with evidence, not a merged change.

## 1. Frame

- Write the claim in one sentence that a run could prove false.
- Read `docs/principles.md` and `goals.json` if they exist. Name the principle the idea
  leans on or breaks, and the goal it should move. If it breaks a principle and moves no
  goal, reject it now and say so. That is a complete answer.
- Say what result would mean adopt, and what would mean reject, before you run anything.
- Look for an earlier verdict in the project's decision record. Do not repeat a run unless
  something it depended on has changed.

## 2. Find the cheapest run that decides it

Go to the source: the code, the official docs, the real output. Look up versions, prices,
and product behavior; memory is not a source. Then run the smallest experiment on the real
thing, in a scratch worktree. Test the assumption most likely to kill the idea first.

## 3. Make the number trustworthy

1. Run each side at least five times, alternating A, B, A, B. Report the median and the
   range. A gap inside the range is no gap. An agent run is costlier: two per side at
   least, and read the ones that flipped.
2. Both sides get the same data, flags, versions, and cache state.
3. Name what limits the result. If you cannot, the result is inconclusive.
4. Confirm the work happened: outputs are right, errors are counted, nothing was skipped.
5. Give the gain as a share of what the user waits for, not only of the piece you timed.

## 4. Verdict

Lead with one word, then the evidence.

| Verdict | When |
| :- | :- |
| **Adopt** | The result you named in step 1 appeared, by more than the noise, no goal crossed its limit, and no principle breaks |
| **Reject** | No measurable gain. Remove what you built |
| **Ask** | A real gain that breaks a principle, or what remains is a preference. Give your pick and its cost |
| **Inconclusive** | The run could not decide. Name the run that would. This is not an adopt |

Mark each statement as observed, inferred, or guessed. Append the claim, the numbers, the
verdict, and what would reopen it to the project's decision record (`docs/decisions.md`
unless it has another). If someone else owns that record, give them the entry instead. If the verdict settles a kind of choice that will come back,
propose a line for `docs/principles.md`.

To retest a Claude Code setup (CLAUDE.md, hooks, skills, plugins), follow
`references/config-retest.md`.
