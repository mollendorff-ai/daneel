# Session rules

How long AI sessions run and how work is handed over. Token figures are working limits chosen by LC, not measurements.

## Handoff at about 200K tokens, never past 300K

- At about **200,000 tokens** of context, stop starting new work. Finish or park the current step, then write a handoff.
- **Never go past 300,000 tokens.** Past that point, quality and recall get worse and cost rises. If you reach it, stop and hand off at once.
- Count conversation context, not only your own output.

## What the handoff holds

Keep it short. It is the only thing the next session can rely on.
- The result so far, in plain words, first.
- Branch name, open pull request numbers and whether CI passed.
- What is done, what is not, and what is blocked.
- Open questions for LC, each as one line.
- Standing rules that apply (point to `AGENTS.md`, do not copy it).

## Keep only the latest handoff

Store one handoff, replacing the previous one. Do not pile up old handoffs: they go stale and contradict each other. If it is in a file, overwrite the file. Anything that must outlive it belongs in an ADR, the roadmap or the research notes.

## Branch and pull request only

All work goes through a branch and a pull request. Never push to main. Crew pull requests merge when their checks are green; rule changes and releases still wait for LC's yes (`AGENTS.md` rule 3). Don't change repo settings or the repo description.

## Starting a session

Read `AGENTS.md`, this file, then the latest handoff. Trust the repo over memory: check the branch and pull request state before acting.
