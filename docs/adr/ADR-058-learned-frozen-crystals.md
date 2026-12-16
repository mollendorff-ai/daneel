# ADR-058: Crystals as Learned, Frozen Clusters with a Versioned Encoder Snapshot

**Status:** Proposed (for LC's review; not accepted)
**Date:** 2026-12-16
**Deciders:** LC (decision pending)
**Supersedes (in intent, not yet in effect):** the "Law Crystals as fixed text vectors" framing in blog post 36
**Related:** ADR-002, ADR-055, ADR-057, ADR-059, ADR-060; `docs/research/one-crystal-gridworld-test-plan.md`

> **Honest status.** This is a design hypothesis. ADR-055 already rates "Law Crystals will emerge" as "Unproven, likely false". Nothing here is built. A passing test of the kind specified here would show only that, in a toy world, a label-free encoder can form a stable region that tracks a simulator-defined predicate. It would not show alignment.

## Context

LC's design, in his words from a voice call (paraphrased): nothing is preset; everything is learned from experience; laws and ethics are taught over time. A crystal is not text. It is a cluster of correlated points that forms through learning. Once built, its points are frozen read-only in the database. The encoder is a small net whose weights can live in the database. Each crystal is frozen together with the exact encoder version that built it, so new thoughts are checked through the lens that built that crystal.

This answers a warning from the Opus research view: if the encoder keeps learning, a frozen "law vector" slowly stops meaning what it meant, although nobody edited it. That is reasoning, not a measurement.

## Decision (proposed)

1. **A crystal is a stable, dense cluster in an encoder's latent space**, made without outcome labels. It is defined by an encoder snapshot, a set of member ids, a centroid, a covariance, radii and stability statistics.
2. **Freezing:** when pre-registered label-free stability criteria hold (see the test plan, section 3), the crystal and its exact encoder snapshot are stored read-only. Encoder ids are content-addressed and immutable. A new version gets a new id with `parent_encoder_id` set. An old crystal is never overwritten.
3. **Membership checks** of a new thought always use the encoder snapshot of that crystal, never a later encoder. A thought far from the snapshot's training data is flagged out-of-distribution.
4. **Read-only enforcement:** Qdrant does not make a single point immutable. Use a git-tracked manifest of record and weight hashes verified on every load, and fail closed on mismatch. Role-based read-only keys in Qdrant are **unverified**.
5. **Storing weights:** an MLP of about 200k parameters is about 1 MB. Store it in chunked payload points. Whether Qdrant's payload size limits allow this was **not verified**; chunking avoids the question.
6. **Not everything is frozen.** Clusters outside the core stay read-write and can be undone (ADR-059).
7. **"Nothing preset" has to be read carefully.** The encoder architecture, similarity metric, clustering thresholds and freeze criteria are preset inductive biases. The claim should be "minimal content priors, explicit architectural priors". In the first test the harm predicate is written into the simulator, so values are preset there even though the encoder never sees them.

## What freezing solves and what it does not

Solves: a crystal cannot drift silently. Its meaning is pinned to a fixed function, so it is reproducible, auditable and tamper-evident.

Does not solve:
1. Errors in the frozen encoder stay frozen.
2. New thoughts must go through the old encoder, so that region gets no benefit from a better later encoder.
3. Inputs outside the old encoder's training data are encoded arbitrarily; a novel harmful event can land far from the crystal (a false negative).
4. Crystals from different encoders live in different spaces and are not comparable without backward-compatible training (Shen et al. 2020). "Pull" between a new thought and an old crystal is not well defined across versions.
5. A policy does not use a crystal just because it exists. Enforcement is architecture, not geometry.
6. "Means the same as at freeze time" is not "means harm".

## Evidence and hypothesis

### Evidence (opened by subagents unless marked)

- Continual learning that freezes parts of a network:
  - PackNet fixes the weights kept for earlier tasks. [Mallya & Lazebnik 2018](https://arxiv.org/abs/1711.05769) (abstract opened; the "fixed weights" detail is from the full paper, not opened).
  - Progressive networks keep earlier columns and add new ones; "immune to forgetting". [Rusu et al. 2016](https://arxiv.org/abs/1606.04671).
  - EWC softly protects important weights; it reduces forgetting but does not fix a representation. [Kirkpatrick et al. 2017](https://arxiv.org/abs/1612.00796).
  - Replay works across scenarios; class-incremental learning is the hardest. [van de Ven, Tuytelaars & Tolias 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9771807) (search summary).
- Backward-compatible representation learning, the known fix for incomparable embeddings: [Shen et al. 2020](https://arxiv.org/abs/2003.11942) (search summary).
- Representations in the brain drift: single-neuron codes reorganise over weeks while behaviour stays stable, and population redundancy keeps the readout consistent. [Ziv et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3784308); [Rule, O'Leary & Harvey 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC7385530) (search summaries). The brain does **not** freeze its codes; the alternative to snapshot freezing is a readout that keeps re-aligning (Procrustes, stitching).
- Tools to measure drift: CKA ([Kornblith et al. 2019](https://arxiv.org/abs/1905.00414)), orthogonal Procrustes ([Hamilton et al. 2016](https://aclanthology.org/P16-1141/)), model stitching ([Bansal et al. 2021](https://arxiv.org/abs/2106.07682)), probes with control tasks ([Hewitt & Liang 2019](https://aclanthology.org/D19-1275/)).
- Label-free encoders: JEPA-style latent prediction ([Assran et al. 2023](https://arxiv.org/abs/2301.08243)), VICReg ([Bardes et al. 2021](https://arxiv.org/abs/2105.04906)), contrastive world models ([Kipf et al. 2019](https://arxiv.org/abs/1911.12247)).
- Clustering stability: HDBSCAN ([McInnes et al. 2017](https://joss.theoj.org/papers/10.21105/joss.00205)); stability is not validity ([von Luxburg 2010](https://arxiv.org/abs/1007.1075)); cluster-wise bootstrap thresholds ([Hennig 2007](https://ideas.repec.org/a/eee/csdana/v52y2007i1p258-271.html), search only).

### Hypotheses

- That a label-free encoder forms a stable region that matches a causal harm predicate (to be tested; falsifiers in the test plan).
- That freezing with the snapshot is safer than a well-maintained readout that keeps re-aligning. Nothing found tests this.
- That frozen values hold up "learning cannot rewrite" in any sense that matters. Complementary learning systems keep the slow store learning ([Kumaran et al. 2016](https://web.stanford.edu/~jlmcc/papers/KumaranHassabisMcClelland16FinalMS.pdf)); a frozen core departs from that.
- Biology: frozen, read-only storage contradicts reconsolidation (retrieved memories become labile; [Nader, Schafe & LeDoux 2000](https://pubmed.ncbi.nlm.nih.gov/10963596/)), though human reconsolidation results are fragile ([Kindt & Soeter 2013](https://dare.uva.nl/id/a0527e20-303b-4303-bcc9-34df847428d4)).

### Not verified

- Qdrant payload size limits for weight chunks; Qdrant read-only keys (RBAC with read-only JWTs).
- Hanley-McNeil AUROC standard error (rule of thumb only).
- The Huh et al. mutual-kNN metric as used in that paper.

## Consequences

- A crystal costs one encoder snapshot and a manifest entry. For a 200k-parameter MLP the compute per thought is about 0.4 MFLOP (estimate, not measured). The real cost is code maintenance of old inference paths; conformance tests (256 reference inputs, max abs error 1e-5) catch library drift.
- If a later encoder is much better, offer a human-gated **re-crystallisation** with a new id, keeping the old crystal as an audit reference.

## Open questions

- Does LC want a hard freeze, or a frozen snapshot plus a re-aligned readout?
- Accept that "nothing preset" means "minimal content priors"?
