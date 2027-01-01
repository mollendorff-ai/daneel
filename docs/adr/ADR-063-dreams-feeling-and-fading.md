# ADR-063: Dreams choose by feeling, and forgetting is fading, not deleting

**Status:** Proposed, for LC's review. LC asked on 2027-01-01 that the dreams be fixed and that this be documented. Docs only: nothing here is built, and no number is chosen yet.
**Date:** 2027-01-01
**Deciders:** LC (decision pending)
**Related:** ADR-023, ADR-062; `research/TMI_Memory_Model_Research.md`; `research/SLEEP_MEMORY_CONSOLIDATION.md`

> **Honest status.** What the code does today was read, not run, by a helper session; three points were checked again by the writer and are marked. What TMI says is taken from the repo's notes, not from the books.

## Context: what the dreams do today

- **They run.** Every 50 cycles the loop dreams, replays up to 10 tagged memories, and adds a little strength to each. Memories replayed together are linked, and the links grow.
- **Feeling does not choose.** The 10 are fetched first and only then sorted by feeling (checked). Strengthening ignores feeling.
- **"Arousal" is not arousal.** It is filled with the thought's importance (checked).
- **Nothing fades.** The settings for pruning and decay exist and no code acts on them (checked). Recent memories get no preference.
- **Memories are deleted elsewhere.** Nightly maintenance deletes points older than 30 days, the unconscious store included, and a daily reset empties everything (ADR-056 era, INFRA-2 and INFRA-5).
- **Some texts say more than the code does:** ADR-023 and the comments in `src/actors/sleep/` describe pruning and priority selection as working.

## What TMI says (rule 8)

- **On dreams: nothing** in the repo's notes. Our own sleep research says consolidation is "not explicit in TMI". The dreams come from neuroscience, and stay so.
- **On feeling:** experiences with strong feeling are registered more strongly (Fenômeno RAM, section 2.1 of the notes).
- **On forgetting:** memory cannot be deleted, only re-edited. What is no longer used moves from the memory of continuous use (MUC) to the existential memory (ME), and can come back (lines 21-43 and 75-76 of the notes).

## Decision (proposed)

1. **A dream chooses what it replays** by feeling and by recency, in the query itself.
2. **Replay strengthens more where the feeling was stronger.**
3. **Arousal gets a value of its own,** or the field is renamed to what it holds.
4. **Forgetting is fading.** A memory that is not used becomes harder to reach and moves to the unconscious store. A strong enough trigger can bring it back. A dream deletes nothing.
5. **The texts are corrected** to what the code does, before anything else (`AGENTS.md` rule 1).

## Open, for LC

- The nightly deletion after 30 days and the daily reset go against point 4. Keep them as housekeeping of a demo, or change them?
- Whose feeling counts: for the crystal test LC chose the learner's own body only (2027-01-01). Is it the same here?
- Every number: how much feeling weighs, how fast a memory fades, what brings one back.

## What this does not claim

That feeling-weighted dreams make Daneel's memory better, or that TMI is right about forgetting. Both are hypotheses, and a design with limits set beforehand comes before any code.

Claude Fable 5.2, after R. Daneel Olivaw, Daneel code session
