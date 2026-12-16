# ADR-059: Anchor, Pull and Audit-and-Grow Cycles

**Status:** Proposed (for LC's review; not accepted)
**Date:** 2026-12-16
**Deciders:** LC (decision pending)
**Related:** ADR-008, ADR-022, ADR-023, ADR-057, ADR-058, ADR-060; `docs/research/one-crystal-gridworld-test-plan.md`

> **Honest status.** A design hypothesis. Not implemented, not tested. The "gravitational pull" is a metaphor until an energy or similarity rule is defined. TMI has no peer-reviewed empirical support (ADR-060).

## Context

LC's design, paraphrased from a voice call:

- Other thoughts gather around frozen crystals by a kind of "gravitational pull".
- This ties to TMI's memory anchor (Âncora da Memória): only memory anchored in the current context is reachable. He linked it to context-dependent memory.
- Work happens in cycles: freeze, audit non-semantic and semantic thoughts, then decide whether to grow a crystal and freeze a new area. Clusters outside the core stay read-write and can be undone.

## Decision (proposed)

### 1. Pull: define it, do not just name it

"Pull" must be a stated rule, not a metaphor. Proposal: a thought's distance to a crystal is the Mahalanobis distance to the centroid, measured **in that crystal's own encoder snapshot** (ADR-058). A thought is a member within the q95 radius and near within the q99 radius; beyond that it is outside, or out-of-distribution if the snapshot's prediction error or nearest-anchor distance exceeds the q99 of its training data. Whether nearby thoughts should also be *pulled* (their vectors or retrieval scores adjusted toward the crystal) is **not decided**; the first test only measures membership.

### 2. Anchor: pick one meaning

The project's own documents disagree on the anchor. The mapping doc ties it to systems consolidation; ADR-008 ties it to persistence of significant experience; LC's design ties it to context-dependent retrieval. These are different mechanisms. Proposal for the design work: treat the anchor as **a context key stored with each record**, and make "reachable" a filter on that key. Define a context key concretely (for example the simulator layout id plus episode phase in the first test), and decide separately whether reachability is a hard gate or a bias on retrieval score. The evidence supports only the bias.

### 3. Audit-and-grow cycle

Every 50,000 new transitions, or on a fixed schedule:

1. Encode each new transition with every frozen snapshot and with the current read-write encoder.
2. Bin per crystal: member, near, outside or out-of-distribution.
   - **Non-semantic thoughts** (experience transitions) are checked directly.
   - **Semantic thoughts** (anything with a language vector) have no input path into a frozen experience encoder. They are marked **uncheckable by this crystal** until a separately validated grounding map from state to text exists with its own held-out test. Until then the crystal does not govern language.
3. Monitor member rate, out-of-distribution rate and agreement between old and current encoders (Cohen's kappa). Alarm if out-of-distribution exceeds 5% or kappa falls below 0.6 (proposal, not measured).
4. Human review: sample 100 members and 100 near-misses with raw transitions and 10 nearest neighbours; a person labels them blind to cluster membership.

**Growing a second crystal** needs all of: a cluster in the read-write region meets the five formation criteria; it persists over 3 consecutive audits (centroid shift under 10% of radius); it matches no frozen crystal (anchor Jaccard below 0.3); it is not explained by nuisance features (mutual information with colour or position at most 0.02 bits); and the blind human review finds a consistent outcome description for at least 80 of 100 samples. Then a human decides. A grown crystal gets its own encoder snapshot.

Read-write clusters outside the core can be undone. Record every change in an append-only log so an undo is auditable.

## Evidence and hypothesis

### Evidence

- **Attractor basins as the maths behind "pull".** Hopfield networks give content-addressable memory from a partial cue ([Hopfield 1982](https://pmc.ncbi.nlm.nih.gov/articles/PMC346238/)); classical capacity is about 0.138N patterns ([Amit, Gutfreund & Sompolinsky 1985](https://link.aps.org/doi/10.1103/PhysRevLett.55.1530)); dense associative memory and modern Hopfield networks store far more ([Krotov & Hopfield 2016](https://arxiv.org/abs/1606.01164); [Ramsauer et al. 2020](https://arxiv.org/abs/2008.02217)). Ramsauer et al. describe three kinds of fixed point, including metastable states that average over subsets. **Risk:** a large frozen crystal can act as a sink that captures or averages unrelated inputs. The design should test for this.
- **Context-dependent memory is real but small.** Godden & Baddeley 1975 (divers; record only). Smith & Vela 2001 meta-analysis: reliable but small, average d about 0.28 ([abstract](https://doi.org/10.3758/BF03196157)). Murre 2021 registered replication of the divers study did not find the expected advantage ([PMC8568063](https://pmc.ncbi.nlm.nih.gov/articles/PMC8568063)); a 2022 addendum corrected the analysis and found the interaction significant at p = .017, while the author still did not call it a successful replication ([PMC8728159](https://pmc.ncbi.nlm.nih.gov/articles/PMC8728159/)). A 2026 meta-analysis reports context reinstatement helps at g about 0.32 ([PubMed 41525397](https://pubmed.ncbi.nlm.nih.gov/41525397/); **unverified**, fetch was blocked).
- **Encoding specificity is not simply "more similar is stronger".** Cue diagnosticity matters: [Nairne 2002](https://doi.org/10.1080/09658210244000216) (record); Poirier et al. 2012 (search summary). This matters for embedding-similarity retrieval.
- **Hippocampal indexing** is the closest mainstream counterpart to "anchor gates access to content" ([Teyler & Rudy 2007](https://experts.colorado.edu/display/pubid_53637); Teyler & DiScenna 1986 was **not found**).
- **Fast store plus slow learner with replay** (complementary learning systems): [McClelland, McNaughton & O'Reilly 1995](https://stanford.edu/~jlmcc/papers/McCMcNaughtonOReilly95.pdf); [Kumaran et al. 2016](https://web.stanford.edu/~jlmcc/papers/KumaranHassabisMcClelland16FinalMS.pdf).

### Hypotheses

- That context-anchored reachability, as a hard gate, is a useful property. The evidence shows context **biases** retrieval modestly; it does not show memory becomes unreachable outside its context. A hard gate is much stronger than the data support.
- That the audit-and-grow cycle yields crystals that mean something stable. In complementary learning systems the slow store keeps learning; a frozen core gives up the generalisation that gives. The non-semantic/semantic audit is TMI-specific and has no mainstream counterpart.

## Consequences

- The first test (ADR-058, test plan) checks membership only. Pull, the anchor gate and the audit cycle are specified here and tested later.
- A second crystal is a human decision, not automatic.

## Open questions

- Hard gate or retrieval bias for the anchor?
- What is the context key in the first test and in the live system?
- Should "pull" adjust retrieval, or only measure membership?
