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

### 2. Anchor: a strong pull (retrieval bias), not a hard gate (LC's decision)

The project's own documents disagree on the anchor (mapping doc: systems consolidation; ADR-008: persistence of significant experience; LC's design: context-dependent retrieval). LC's decision: the anchor is **a context key stored with each record, and it works as a strong pull on retrieval, not a hard gate.** A strong cue, such as a smell, can still unlock other memories.

Proposed scoring shape (an engineering abstraction, not derived from the literature; the numbers are not from the evidence): retrieval score = cue similarity, multiplied or boosted by a context-match term, with a strong enough cue able to override a context mismatch. Define the context key concretely in each setting (in the first test: layout id plus episode phase).

**Why bias and not gate:**
- Context-dependent effects are real but modest and conditional. Smith & Vela's meta-analysis finds them "reliable", and finds they shrink with overshadowing, **outshining** (a strong non-context cue at test) and mental reinstatement of context ([abstract](https://doi.org/10.3758/BF03196157), opened). The often-quoted pooled effect of about d = 0.28 was **not** in the abstract and is **unverified**.
- Cue quality depends on **diagnosticity**, not simply on matching the encoding context: "raising cue-trace match can improve, have no effect, or even decrease retention" ([Nairne 2002](https://doi.org/10.1080/09658210244000216), abstract opened).
- Encoding specificity says a cue helps to the extent it was encoded with the item ([Tulving & Thomson 1973](https://doi.org/10.1037/h0020071); **text not opened**, metadata only). Tulving's later "synergistic ecphory" frames retrieval as the joint product of trace and cue ([Tulving 1983, via the 1984 BBS précis](https://doi.org/10.1017/S0140525X0004440X), précis abstract opened; the book itself was not).
- The flagship demonstration, Godden & Baddeley 1975 (divers; [abstract via Crossref](https://doi.org/10.1111/j.2044-8295.1975.tb01468.x); the paper itself was not opened), is not firm: a registered replication with 16 divers "did not find that recall in the same context... was better" ([Murre 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8568063), opened); an addendum after a corrected analysis found the interaction significant (p = .017) but still called it "not a successful replication" ([Murre 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8728159), opened).
- Smell: odour-cued memories were rated "significantly more emotional" and more "brought back" than visual or verbal cues ([Herz & Schooler 2002](https://doi.org/10.2307/1423672), abstract opened), and a review finds "at least preliminary evidence" that odours cue autobiographical memories more effectively ([Chu & Downes 2000](https://doi.org/10.1093/chemse/25.1.111), abstract opened). **Neither shows odours unlocking memories that other cues cannot reach.** The supported claim is vivid, emotional recollection; "smell unlocks hidden memories" goes beyond the data.

So the evidence supports "bias, not gate", and supports that a strong cue can retrieve memories encoded in another context (outshining). It does not support a hard gate.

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

### 4. Tie to the sleep cycle (LC, 2026-12-16)

LC noted that Daneel already has sleep cycles where memory gets consolidated and that learning from sleep or dreaming happens there. Proposal: the **audit** and the **build of a candidate crystal** happen in a software sleep phase, so that waking operation is never disturbed and the old crystal stays in service. In the repo today (`src/actors/sleep/`, `src/main.rs` around lines 394 and 560-660) the "mini-dream" runs every 50 queued activities for about 5 seconds: it replays up to 10 candidates, strengthens consolidation and co-replay associations, and every 5th dream runs k-means with a silhouette score. It does not train an encoder or build crystals. An audit-and-grow sleep phase (longer, human-triggered, interleaving old crystal members with new material) would be new work; see ADR-058 for the protocol and evidence. The research on sleep is mixed: targeted reactivation has a small effect (Hedges' g about 0.29, [Hu et al. 2020](https://doi.org/10.1037/bul0000223)) and the robustness of slow-wave-sleep benefits is questioned ([Cordi & Rasch 2021](https://doi.org/10.1016/j.conb.2020.06.002)). **Hypothesis only** that a sleep phase improves crystal building in software.

### 5. The caregiver is a fixed, scripted program outside her (LC, 2026-12-16)

LC decided that the caregiver is **not LC and not a person in the loop**. It is a scripted program outside Daneel, because human infants are trained by human caregivers who pass experience along, while she is "the first of her kind" (LC's words: a metaphorical Adam or Eve) and learns from people only indirectly. From here on this ADR refers to Daneel as "she". The project name is **not** changed; the name is still under discussion with LC.

Proposed rules for the script (all design choices, none tested):
- **Simple and fixed.** It reacts to what she does and learns nothing itself. It has no hidden state that changes over time.
- **Written down in plain words** and reviewed by LC, in the way a parent thinks through how to raise a child. A rule that cannot be stated in a sentence does not go in.
- **Outcome-blind**, as in the test plan: it may depend on her actions, object positions and time, never on harm outcomes or labels. This keeps the human experience reaching her indirectly instead of copying answers into her input.
- **Every lesson is logged** (which rule fired, when, on what she did), so we can later check exactly what she was taught. The log is append-only and hashed with the crystal's manifest.
- **Versioned.** The script has an id and a hash. A crystal records which caregiver version shaped it, the same way it records its encoder snapshot.
- **Open limit:** a fixed script carries its writer's assumptions into her. That is a bias channel, not a neutral teacher. The log lets us audit it; it does not remove it.

Long-term idea, **hypothesis and not a plan**: if she ever grows up and learns meaning and reacts to the real world, she might become the next caregiver. Nothing here shows she could; it is recorded as a roadmap item only (CRYSTAL-13).

## Evidence and hypothesis

### Evidence

- **Attractor basins as the maths behind "pull".** Hopfield networks give content-addressable memory from a partial cue ([Hopfield 1982](https://pmc.ncbi.nlm.nih.gov/articles/PMC346238/)); classical capacity is about 0.138N patterns ([Amit, Gutfreund & Sompolinsky 1985](https://link.aps.org/doi/10.1103/PhysRevLett.55.1530)); dense associative memory and modern Hopfield networks store far more ([Krotov & Hopfield 2016](https://arxiv.org/abs/1606.01164); [Ramsauer et al. 2020](https://arxiv.org/abs/2008.02217)). Ramsauer et al. describe three kinds of fixed point, including metastable states that average over subsets. **Risk:** a large frozen crystal can act as a sink that captures or averages unrelated inputs. The design should test for this.
- **Context-dependent memory:** see section 2 for the checked sources and their limits. A 2026 meta-analysis reporting that context reinstatement helps at g about 0.32 ([PubMed 41525397](https://pubmed.ncbi.nlm.nih.gov/41525397/)) was **not opened** (fetch blocked) and is unverified.
- **Encoding specificity is not simply "more similar is stronger".** Cue diagnosticity matters (Nairne 2002, section 2; Poirier et al. 2012, search summary only). This matters for embedding-similarity retrieval.
- **Hippocampal indexing** is the closest mainstream counterpart to "anchor gates access to content" ([Teyler & Rudy 2007](https://experts.colorado.edu/display/pubid_53637); Teyler & DiScenna 1986 was **not found**).
- **Fast store plus slow learner with replay** (complementary learning systems): [McClelland, McNaughton & O'Reilly 1995](https://stanford.edu/~jlmcc/papers/McCMcNaughtonOReilly95.pdf); [Kumaran et al. 2016](https://web.stanford.edu/~jlmcc/papers/KumaranHassabisMcClelland16FinalMS.pdf).

### Hypotheses

- That a context-anchor bias, as scored above, is a useful property. The evidence shows context **biases** retrieval modestly. The proposed scoring form is an engineering choice; the cited literature does not give its parameters.
- That the audit-and-grow cycle yields crystals that mean something stable. In complementary learning systems the slow store keeps learning; a frozen core gives up the generalisation that gives. The non-semantic/semantic audit is TMI-specific and has no mainstream counterpart.

## Consequences

- The first test (ADR-058, test plan) checks membership only. Pull, the anchor gate and the audit cycle are specified here and tested later.
- A second crystal is a human decision, not automatic.

## Open questions

- Answered by LC (2026-12-16): retrieval bias, a strong pull, not a hard gate.
- Still open: what is the context key in the first test and in the live system, and how strong the bias should be.
- Should "pull" adjust retrieval, or only measure membership?
