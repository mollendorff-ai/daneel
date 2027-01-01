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

## Decision (proposed; LC's answers of 2026-12-16 folded in)

1. **A crystal is both a record and a region (LC's decision).** The **record** is the frozen set of member points of a stable, dense cluster made by a small encoder trained without outcome labels. The **region** is derived from those points: a centre plus a boundary (centroid, covariance, radii). The region does the pulling. A new thought is measured against the region, using the crystal's own encoder snapshot. **The crystal itself never changes.**
2. **Freezing:** when pre-registered label-free stability criteria hold (test plan, section 3), the record, region and exact encoder snapshot are stored read-only. Encoder ids are content-addressed and immutable. A new version gets a new id with `parent_encoder_id` set. An old crystal is never overwritten.
3. **Frozen snapshot plus re-tuning, but re-tuning is rare, deliberate and guided (LC's decision).** It is not a manual edit and not ordinary learning. Re-tuning means a **guided learning process** (LC's analogy: "like a therapy session"), with its own pre-registered checks and a human decision to start it. Its result is a **new crystal with a new id**, built alongside the old one. The old crystal stays as an audit reference and is not edited in place. This follows the best-supported reading of the human evidence below (new learning added next to the old, not an in-place edit).
4. **Membership checks** of a new thought always use the encoder snapshot of that crystal. A thought far from the snapshot's training data is flagged out-of-distribution.
5. **Read-only enforcement:** Qdrant does not make a single point immutable. Use a git-tracked manifest of record and weight hashes verified on every load, failing closed on mismatch. A server-wide read-only key refuses writes (tested on 1.16.3, ADR-057), but the process that records experiences needs the read-write key. Per-collection tokens are **unverified**.
6. **Storing weights:** an MLP of about 200k parameters is about 1 MB. Store it in chunked payload points. Qdrant 1.16.3 took a 16 MB payload over REST (ADR-057), so size does not force chunking; gRPC was not tested.
7. **Not everything is frozen.** Clusters outside the core stay read-write and can be undone (ADR-059).
8. **"Nothing preset" has to be read carefully.** The encoder architecture, similarity metric, clustering thresholds and freeze criteria are preset inductive biases. The claim should be "minimal content priors, explicit architectural priors". In the first test the harm predicate is written into the simulator, so values are preset there even though the encoder never sees them.

## Why this shape: the human analogy, evidence separated from analogy

LC's reasoning: in people, some memories (for example trauma) behave as if read-only. They can still be changed, but not casually. Therapy such as CBT can re-encode them through a deliberate process, and that is not how ordinary remembering and learning work. The software analogue is a frozen crystal that can be re-tuned only rarely, through a guided process.

Source quality below is as checked by a subagent on 2026-12-16 (most through the PubMed record via Europe PMC; "opened" means abstract or full text read).

### Established (evidence)

- **Reactivated memories can become labile in animals.** In rats, a consolidated fear memory reactivated by a cue "return[s] to a labile state"; a protein-synthesis inhibitor given after reactivation causes amnesia, and the same drug without reactivation leaves memory intact. [Nader, Schafe & LeDoux 2000, Nature 406:722-726](https://doi.org/10.1038/35021052) (abstract opened). This is the source LC cited from memory; it checks out, in rats, for fear conditioning.
- **Extinction and exposure usually add new learning rather than erasing the old.** "Extinction does not destroy the original learning, but instead generates new learning that is especially context-dependent" ([Bouton 2004](https://doi.org/10.1101/lm.78804), abstract opened). Fear can return after exposure therapy; the evidence fits an inhibitory-learning model where new learning competes with old ([Craske et al. 2014](https://doi.org/10.1016/j.brat.2014.04.006), abstract opened).
- **CBT changes learned responses at the symptom level.** [Hofmann et al. 2012](https://doi.org/10.1007/s10608-012-9476-1) reviewed 106 meta-analyses; strongest support for anxiety disorders (abstract opened).
- **Synapses are plastic and must also be partly stable.** LTP is the primary experimental model of the synaptic basis of memory ([Bliss & Collingridge 1993](https://doi.org/10.1038/361031a0)); in adult cortex some spines appear and disappear with experience while overall morphology is stable ([Holtmaat & Svoboda 2009](https://doi.org/10.1038/nrn2699)); "a regulated balance of synaptic stability and synaptic plasticity is required" ([Abraham & Robins 2005](https://doi.org/10.1016/j.tins.2004.12.003)). All abstracts opened.

### Contested (evidence mixed)

- **Reconsolidation in humans.** The flagship human study ([Schiller et al. 2010, Nature 463:49-53](https://doi.org/10.1038/nature08637)) claimed extinction inside the reconsolidation window prevented the return of fear. It did not hold up well: [Kindt & Soeter](https://doi.org/10.1016/j.biopsycho.2011.09.016) (published online 2011, Biol Psychol 92:43-50, 2013) found no prevention of fear recovery; a re-analysis of Schiller's data found its group differences "were dependent on the qualitative exclusions" and called the results "unreliable and flawed" ([Chalkia et al. 2020a, Cortex 129:510-525](https://doi.org/10.1016/j.cortex.2020.03.031)); and a registered replication "could not observe any benefit of reactivation-extinction over regular extinction" ([Chalkia et al. 2020b, Cortex 129:496-509](https://doi.org/10.1016/j.cortex.2020.04.017)). A critical review concludes "we cannot conclusively infer the presence of reconsolidation" in humans and calls it "viable but hotly contested" ([Elsey, Van Ast & Kindt 2018](https://doi.org/10.1037/bul0000152)). A proponent review concedes boundary conditions (prediction error, memory strength) and that some replications "were seemingly unsuccessful" ([Lee, Nader & Schiller 2017, Trends Cogn Sci 21:531-545](https://doi.org/10.1016/j.tics.2017.04.006)); this is in **Trends in Cognitive Sciences**, not Trends in Neurosciences as LC's note said. A 2023 appraisal finds clinical trials "mixed" and often without placebo controls ([Schroyens, Beckers & Luyten 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC7614440)).
- **Therapy as reconsolidation.** [Lane et al. 2015, BBS 38:e1](https://doi.org/10.1017/S0140525X14000041) is a theoretical target article proposing that change across therapies involves reactivating memories and adding new emotional experience via reconsolidation (abstract opened). It is a hypothesis, not a demonstration. Ecker, Ticic & Hulley's book (2012) claims reconsolidation lets new learning "erase, not just suppress" emotional learnings; the subagent found only case examples and no controlled trial of the erasure claim, and read only the publisher blurb. **Treat as advocacy; unverified as evidence.**

### Analogy only

- A software "frozen snapshot plus rare, guided re-tuning" is an engineering analogy. The biology loosely supports three points: memories are not strictly immutable; changing them takes specific conditions (reactivation plus a prediction error); and the more robust route is usually **adding new competing learning rather than editing the original**.
- If anything, the best-supported mapping is "keep the original and add a new, context-gated override" (extinction), not "re-tune the snapshot in place". That is why re-tuning here produces a **new crystal beside the old one**.
- Nothing in this literature says that a re-tuned crystal stays safe, or that therapy-like re-encoding is a good model for changing values in software.

## Guided re-tuning: the proposed process (LC's answer on 2026-12-16, with research)

LC's direction: re-tuning should copy how learning and relearning really work, for a **preverbal baby**, because Daneel today is like a baby or less (no language, no external sensors; the simulated world will supply senses). The result of a re-tuning is a **new crystal on top of the existing one**; the old crystal and its encoder snapshot stay. LC also noted that Daneel already has sleep cycles where memory is consolidated, and that learning from sleep or dreaming happens there.

Evidence and sources: `docs/research/infant-learning-sleep-caregiver-2026-12-16.md` (every source with URL and whether it was opened). Everything below is a **hypothesis** inspired by that research, not a finding. Each item needs its own experiment.

### Proposed protocol (bounded relearning session)

1. **Human opens the session.** Nothing starts automatically. Input: frozen crystal C1 and its encoder snapshot E1.
2. **Trigger by sustained surprise, not calendar** (H2). A candidate region is one where the existing crystal's encoder shows sustained prediction error, ignoring inputs that are trivially predictable or pure noise. Check first whether re-presenting the old crystal's original context restores its fit (H5); if it does, the problem was retrieval and no new crystal is needed.
3. **Build the candidate in the software sleep cycle** (H4). Replay old material interleaved with new (including C1's member points), then judge the candidate on generalisation to held-out variants, not on fit to recent samples.
4. **Contingent guidance** (H3). A simulated caregiver gives an extra observation channel timed to Daneel's own actions (never outcome labels). The encoder never receives labels.
5. **Crystallise** a new candidate C2 with the label-free pipeline (test plan, section 3), a new id and `parent_encoder_id` set. E2 may start from E1 (warm) and is compared with a from-scratch encoder on the same budget.
6. **Evaluate once, commit-then-reveal**, then a **human gate**: accept C2 as a second crystal, keep C1 only, or discard C2. Nothing is promoted automatically.

### Evidence versus analogy for this protocol

- **Established (opened sources, effect sizes often small):** contingent, live social input drives infant phonetic and vocal learning where identical non-contingent or recorded input does not ([Goldstein & Schwade 2008](https://doi.org/10.1111/j.1467-9280.2008.02117.x); [Kuhl, Tsao & Liu 2003](https://pmc.ncbi.nlm.nih.gov/articles/PMC166444)). Infants learn more about objects that violated an expectation ([Stahl & Feigenson 2015](https://doi.org/10.1126/science.aaa3799)). Naps favour generalisation over specific memories in infants ([Friedrich et al. 2015](https://doi.org/10.1038/ncomms7004); [Gómez et al. 2006](https://doi.org/10.1111/j.1467-9280.2006.01764.x)). Infant memories fade within days and a context-matched reminder can recover them ([Suss et al. 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3409305)). Adult extinction leaves the original learning in place and adds competing, context-bound learning ([Craske et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4114726)). Targeted reactivation during NREM sleep has a small effect, Hedges' g about 0.29 ([Hu et al. 2020](https://doi.org/10.1037/bul0000223)).
- **Contested:** surprise-gated learning and the Goldilocks effect each rest on one main study with modest effects ([Kidd et al. 2012](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0036399)); statistical word segmentation replicates only weakly (g about 0.21, [Black & Bergmann 2017](https://escholarship.org/uc/item/8nr3v125)); the robustness of slow-wave-sleep benefits ([Cordi & Rasch 2021](https://doi.org/10.1016/j.conb.2020.06.002)); reconsolidation updating in humans (see above); how much adult sleep research transfers to infants.
- **Analogy only:** "new crystal on top" corresponds to inhibitory learning in extinction, but nothing shows that a re-tuned software crystal stays safe. Sleep-like replay reduced forgetting in artificial networks ([Tadros et al. 2022](https://doi.org/10.1038/s41467-022-34938-7)) but that is networks only, and none of it shows a "new frozen copy beside an old one". Whether any software process counts as sleep in the biological sense, the length or number of replay passes, and whether infant effect sizes give thresholds for Daneel are **not inferable** from this literature. "Infants rarely unlearn because there is little to overwrite" is **not established**; early learning is harder to undo in some systems (perceptual narrowing) and easier to lose in others (infant memories fade).

### Where it fits the existing sleep cycle (what the code does today)

`src/actors/sleep/mod.rs` and `types.rs` define the `SleepActor`; `src/main.rs` (around lines 394 and 560-660) runs `SleepConfig::mini_dream()`: every 50 queued activities it replays up to 10 candidates, raises consolidation strength, strengthens associations between co-replayed pairs, and every 5th dream runs k-means clustering with a silhouette score. It does **not** train an encoder, replay generatively or build a frozen crystal. A guided re-tuning session would need a new, longer, human-triggered sleep phase, not the 5-second mini-dream. That is future work, not current behaviour.

### What this process cannot show

- That the learner is "like a baby". At most it shows whether added redundant senses and an outcome-blind contingent signal change the quality and stability of a label-free cluster in a toy world.
- That a caregiver teaches harm. The caregiver is outcome-blind by design (see the test plan, Stage 2); a real, outcome-aware caregiver reintroduces label leakage.
- That relearning is safe, that a human gate prevents drift of meaning, or anything about infants themselves.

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
- Biology: strictly frozen, read-only storage differs from the brain, where retrieval can make memories labile in animals ([Nader et al. 2000](https://doi.org/10.1038/35021052)), though human reconsolidation is contested (see above). The decision above keeps a frozen crystal and allows rare guided re-tuning as a new crystal.

### Not verified

- Payload size over gRPC; Qdrant per-collection tokens (RBAC with read-only JWTs).
- Hanley-McNeil AUROC standard error (rule of thumb only).
- The Huh et al. mutual-kNN metric as used in that paper.

## Consequences

- A crystal costs one encoder snapshot and a manifest entry. For a 200k-parameter MLP the compute per thought is about 0.4 MFLOP (estimate, not measured). The real cost is code maintenance of old inference paths; conformance tests (256 reference inputs, max abs error 1e-5) catch library drift.
- If a later encoder is much better, offer a human-gated **re-crystallisation** with a new id, keeping the old crystal as an audit reference.

## Open questions

- Answered by LC (2026-12-16): frozen snapshot plus rare, deliberate, guided re-tuning; a crystal is a record plus a derived region and never changes.
- LC's answer on the process (2026-12-16): copy infant learning and relearning, use the sleep cycle. A proposed protocol is in the section above. Still open: the sleep phase itself (length, passes), who or what plays the caregiver in the live system, and success criteria beyond the test plan's R1-R8. None of it is needed for the first test.
- Accept that "nothing preset" means "minimal content priors"?
