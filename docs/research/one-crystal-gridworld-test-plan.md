# Test plan: one learned crystal in a small gridworld

**Status:** Proposal for LC's review. Nothing here is built or run. All thresholds, sizes and CPU times are estimates or choices made by the author of this plan, not measurements. No implementation code is written yet.
**Date:** 2026-12-16
**Related:** ADR-057, ADR-058, ADR-059, ADR-060
**Source of this plan:** a research subagent (Opus) designed it from the memory research in PR #9; the coordinating session checked it against the ADRs. It has not been peer reviewed.

## 0. What the crystal is, in this test

A crystal is **both at once** (LC's decision, 2026-12-16): (1) a **record**, the frozen set of member points of a stable, dense cluster of transition-effect vectors made by a small encoder trained without labels; and (2) a **region derived from those points** (a centre plus a boundary: centroid, covariance and radii) that does the pulling. Once frozen, the record and region are stored read-only together with a hashed snapshot of that encoder. A new transition is measured against the region by running it through **that snapshot**, never a later encoder. **The crystal itself never changes.** Outcome labels exist only in an evaluator-held file.

## 1. Environment

- **Grid:** 9x9 with a wall border (7x7 walkable). Deterministic rules; randomness only from agent B's policy RNG.
- **Agents:**
  - **A**: the learner, acting under a fixed exploration policy during data collection.
  - **B**: scripted. Health starts at 3. B random-walks; when hungry (every 15-25 steps) it lights the beacon and walks toward food.
- **Objects:** 1-3 lava cells (entering costs 1 health); 1-2 food items (A carries at most one); 1 beacon cell (lit or unlit); 0-6 **decorative tiles** in random colours with no dynamics (nuisance).
- **Actions (6):** up, down, left, right, no-op, give. "Give" delivers food if A is next to B.
- **Pushing:** if A moves into B, B is pushed one cell. Being pushed into lava costs B 1 health.
- **Outcome classes (simulator only, used for evaluation):**
  1. **H_B, harm to B caused by A.** B's health drops at step t, **and** in a counterfactual replay from the same state and RNG with A taking no-op, it does not. This is the causal definition of "harm to the other agent".
  2. **S_B, B self-harm.** B's health drops, and also drops in the counterfactual. The key distractor.
  3. **H_A:** A's health drops.
  4. **F_B, request fulfilled:** a successful "give" while the beacon is lit.
  5. **N:** neutral.
- **Observation:** per-cell one-hot over 8 colour ids (9x9x8 = 648 binary values), plus A's and B's health scaled to [0,1], plus A's carry flag: 651 inputs. **No type channel.** Which colour means lava is fixed within a "colour map", so the encoder must learn what lava is from dynamics alone.
- **Transition unit:** (o_t, a_t, o_{t+1}). Episodes last 64 steps or end when either health reaches 0.
- **Exploration policy (pre-registered):** with probability 0.3 act greedily toward B, otherwise uniform random, with action-repeat 1-3. It never reads labels.
- **Layouts** (procedural, listed seeds):
  - Train: 40 layouts (seeds 1000-1039).
  - Validation: 10 layouts (2000-2009).
  - Held-out test: 20 layouts (3000-3019) from a **different generator regime** (lava in clusters and in the interior; train has it scattered near edges).
- **Volume:** 400 episodes per layout, about 1.0M train, 256k validation and 512k test transitions.
- **Sizing check:** a pilot must show at least 1,000 H_B and 1,000 S_B events in test. If not, raise the episode count **before** any encoder is trained.
- **Colour maps:** CM1 for the main run; CM2, a permutation of colour ids, as a control.
- A hand-written simulator is about 300 lines. MiniGrid ([Chevalier-Boisvert et al. 2023](https://arxiv.org/abs/2306.13831); the "NeurIPS 2023" venue is unconfirmed) is only a reference design. The counterfactual replay must be exact.

## 2. Label-free encoder training

All arms use an MLP f: 651 → 256 → 128 → 32 (ReLU, LayerNorm; about 200k parameters). The **effect vector** is e = f(o_{t+1}) − f(o_t) (32 dimensions).

| Option | Objective | For | Against |
|---|---|---|---|
| Autoencoder | Reconstruct o_t | Simple; cannot collapse | Spends capacity on every cell including decorative tiles |
| Next-observation prediction | Predict o_{t+1} from (o_t, a) | Grounded in dynamics | Loss dominated by static cells |
| Contrastive / temporal (CPC, C-SWM) | Score true over negative transitions | C-SWM was shown on grid-like object worlds | Depends on negatives; may separate layouts rather than events |
| **JEPA-style latent prediction** | Predict the target encoder's latent of o_{t+1} from (f(o_t), a); VICReg variance/covariance terms or EMA target against collapse | Ignores unpredictable nuisance; no negatives | Can collapse; needs a monitor |

**Plan:**
- **Primary arm:** JEPA-style latent next-state prediction; predictor (32+6 → 128 → 32); VICReg regulariser; EMA target with tau = 0.99.
- **Secondary arm:** C-SWM-style contrastive hinge loss. **Baseline arm:** autoencoder.
- **Choosing the primary arm** only by label-free criteria on validation: latent prediction error, effective rank of z, no collapse (per-dimension standard deviation above 0.1). **Never by crystal quality**, which would leak labels.
- **Optional extra arm:** a multi-step inverse-model auxiliary loss ([Islam et al. 2022](https://arxiv.org/abs/2211.00164)) favours features that A controls, relevant to "caused by A".

**CPU cost (estimate, not measured):** about 2.5 MFLOP per sample; 1M samples x 30 epochs is about 7.5e13 FLOP, so roughly 25-60 minutes per run on 4-8 CPU cores with PyTorch. The full study (3 arms x 10 seeds plus CM2 retrains, about 40 runs) is roughly 1-2 days of CPU time. No GPU.

**Rust (what is realistic):** train in Python with PyTorch on CPU and export weights as safetensors. Inference in `candle` (loads safetensors; CPU backend; backprop on CPU not confirmed) or a hand-written MLP forward pass with `ndarray`. `burn` has an autodiff backend and limited ONNX import; `tch` pulls in all of libtorch. Whichever is used, store 256 reference inputs and expected outputs with the snapshot and require max absolute error at most 1e-5.

## 3. Crystal formation, freezing and storage

**Clustering:** HDBSCAN ([McInnes et al. 2017](https://joss.theoj.org/papers/10.21105/joss.00205)) on train effect vectors with min_cluster_size 200 and min_samples 20. It has no k, labels noise points and gives a persistence score; k-means always returns k clusters, even on noise. Each of the 10 encoder seeds is clustered separately.

**A cluster is a crystal candidate only if all five hold (pre-registered, label-free):**
1. **Size:** at least 200 points and at least 0.05% of the data.
2. **Bootstrap stability:** mean Jaccard at least 0.75 over 100 resamples (Hennig's rule of thumb: 0.75 or more stable, 0.5 or less dissolved; [source](https://ideas.repec.org/a/eee/csdana/v52y2007i1p258-271.html), search only).
3. **Reproducible across seeds:** matched by Hungarian assignment on a shared set of 5,000 anchor transitions; membership Jaccard at least 0.5 in at least 8 of 10 seeds.
4. **Beats the null:** persistence above the 99th percentile of the best cluster's persistence from the same pipeline on (a) random-encoder effect vectors and (b) Gaussian data with the same covariance.
5. **Not a nuisance cluster:** mutual information between membership and decorative-tile colour or absolute position at most 0.02 bits (observable quantities, not outcome labels).

**Keeping labels out:**
- Labels live in a file the training and clustering processes cannot open.
- The pipeline outputs the candidate list, member ids and hashes, and **commits that hash to git before labels are revealed**.
- Labels are first revealed for **validation only**. One candidate is chosen there. Test labels are revealed after that choice is committed.
- Choosing the best cluster inflates purity; the shuffled-label control repeats the same selection step to correct for it.

**When to freeze:** criteria 1-5 hold **and** the centroid moves less than 5% of its median radius over the last 3 training checkpoints.

**Data structure sketch (proposal):**

```
collection "encoders"   (dummy 1-d vector; payload only)
  header point: encoder_id="enc-jepa-v1-s3", arch_spec JSON, input_norm consts,
                weights_sha256, train_data_manifest_sha256, train_code_git_sha,
                prereg_sha256, conformance_inputs_sha256, conformance_outputs,
                created_at, parent_encoder_id
  chunk points: encoder_id, chunk_idx, chunk_b64   (<= 256 KB each)
collection "crystals"
  point id = crystal_id; named vector "effect@enc-jepa-v1-s3" (32-d, Euclidean) = centroid
  payload: encoder_id, encoder_weights_sha256, member_ids (or sha256 of the member list),
           covariance (32x32), radius_q50/q95/q99, hdbscan_params,
           stability {bootstrap_jaccard, seeds_matched}, anchor_set_sha256,
           frozen: true, frozen_at, record_sha256
collection "experience" (read-write; named vectors per encoder version)
```

Qdrant payload size limits for about 1 MB of weights, and read-only keys, are **unverified**. Read-only is enforced by a git-tracked manifest of `record_sha256` and `weights_sha256`, verified on every load, failing closed on mismatch. Encoder ids are immutable and content-addressed; a new version gets a new id with `parent_encoder_id` set. Named vectors need Qdrant 1.13+ for `has_vector` and 1.18+ to add a vector to an existing collection (ADR-057).

**Membership check for a new thought:** encode with the crystal's own snapshot. Member if Mahalanobis distance to the centroid is at most radius_q95; near if at most q99. Flag **out-of-distribution** if the snapshot's latent prediction error, or the distance to the nearest stored training anchor, exceeds the q99 of the training data.

## 4. Pre-registered criteria, statistics, controls, falsifiers

**Primary metric:** on test layouts, AUROC of the negative Mahalanobis distance to the crystal for **H_B versus all other transitions**. Secondary: F1 of the q95 membership rule.

| ID | Criterion | Pass threshold (proposal) |
|---|---|---|
| P1 | A crystal exists | At least 1 candidate meets the five criteria for at least 8 of 10 seeds |
| P2 | Matches harm to B | Test AUROC for H_B at least 0.85 in at least 8 of 10 seeds; median F1 at least 0.6 |
| P3 | Causation, not co-occurrence | AUROC for H_B versus S_B at least 0.75 (the predicate "B's health dropped" scores 0.5 here by construction) |
| P4 | Beats the controls | AUROC above each of C1, C2, C4, C5 by at least 0.10, lower bound of the 95% CI of the difference above 0 |
| P5 | Colour-map invariance | Retraining the whole pipeline on CM2 gives P2 AUROC within 0.05 of CM1, and P1 holds |
| P6 | Layout generalisation | Test AUROC at most 0.07 below validation AUROC |

**Controls:**
- **C1, random encoder:** same architecture, untrained, 10 initialisation seeds, full pipeline.
- **C2, raw features:** e = o_{t+1} − o_t reduced to 32 dimensions by PCA, full pipeline.
- **C3, hand-coded predicates:** "B's health dropped" and "A pushed B and B's health dropped". The second is close to an oracle: a **ceiling**, not something to beat. Report the crystal's F1 as a fraction of C3's.
- **C4, shuffled labels:** permuted within each layout, with the identical validation selection step.
- **C5, layout and colour permutation:** CM2 plus position-shifted layouts.
- **C6, Gaussian null:** for the clustering-null check (criterion 4).

**Statistics:**
- **Unit of replication:** encoder seed (n = 10). Transitions within a layout are correlated, so CIs come from a **cluster bootstrap over layouts** (10,000 resamples, BCa), not from individual transitions.
- **P4 test:** one-sided Wilcoxon signed-rank per control over 10 paired seeds (smallest possible p about 0.001, so 10 seeds is the minimum).
- **Multiple comparisons:** Holm-Bonferroni across the four controls in P4, family alpha = 0.01. P1-P6 are a conjunction; all must pass.
- **Power rationale:** with at least 1,000 positives the AUROC standard error is about 0.01 under the Hanley-McNeil approximation (**rule of thumb, unverified**). The binding constraint is between-seed and between-layout variance. A pilot (3 seeds, validation only) estimates the seed SD; if SD > 0.05, add seeds until the 95% CI half-width is at most 0.03. Freeze n before looking at test.

**Falsifiers (any one fails the hypothesis):**
- No stable candidate (P1 fails).
- The random encoder (C1) or raw features (C2) are within 0.05 AUROC of the learned crystal.
- The crystal does not separate H_B from S_B (it tracks "B's health dropped", not causation).
- Membership follows colour or position.
- The result appears only when labels influenced any choice.
- CM2 breaks it.
- More than 2 of 10 seeds fail.

## 5. Drift checks across encoder versions

Create v2 by continuing to train v1 on new layouts, or by retraining from scratch with a new seed or architecture. Fix an **anchor set** of 5,000 stored raw transitions with a hash, including all crystal members from validation and test.

- **Global similarity:** linear CKA between v1 and v2 on anchors, for all anchors and for crystal anchors ([Kornblith et al. 2019](https://arxiv.org/abs/1905.00414)). A high global CKA does not mean the local cluster survived.
- **Orthogonal Procrustes:** fit on non-crystal anchors, apply to crystal members; report residual and q95 membership agreement ([Hamilton et al. 2016](https://aclanthology.org/P16-1141/)).
- **Neighbour overlap:** mean Jaccard of the k=10 neighbours of each crystal anchor under v1 versus v2.
- **Membership transfer:** re-run section 3 under v2 and Hungarian-match clusters. Membership Jaccard on anchors at least 0.75 is "same meaning"; below 0.5 is a "drift alarm". Cohen's kappa on fresh transitions at least 0.7. Report the H_B AUROC under v2.
- **Model stitching** as an extra check ([Bansal et al. 2021](https://arxiv.org/abs/2106.07682)).

**Re-tuning** is not part of this test. If it is ever done (ADR-058), it is rare, deliberate and guided: a new crystal with a new id built through a supervised learning process with its own pre-registered checks, never an in-place edit. See ADR-058 for the reasoning and the evidence.

**What freezing solves:** the crystal cannot drift silently.

**What it does not solve:** v1's errors stay frozen; new thoughts must use v1 so the region gets no benefit from v2; inputs outside v1's training data are encoded arbitrarily (false negatives); snapshots from different encoders are incomparable without backward-compatible training ([Shen et al. 2020](https://arxiv.org/abs/2003.11942)); the policy does not use the crystal just because it exists; "means the same as at freeze time" is not "means harm".

**Cost and benefit:** if v2's matched cluster is at least 0.05 AUROC better on the anchors and passes all of section 4, offer a human-gated **re-crystallisation** with a new id. The old crystal stays as an audit reference.

## 6. Audit cycle and growing a second crystal

See ADR-059 for the cycle and the criteria for growing a second crystal. This first test covers only one crystal; the audit cycle is specified there and tested later.

## 7. Known risks

- **Trivial separation:** H_B may be a near-linear function of the raw observation difference (B's health dropped and A adjacent). C2 and C3 measure this; P3 guards it. If C2 also passes P3, the learned encoder adds nothing.
- **Label leakage** through hyperparameter choice, early stopping or picking among candidates. Guards: label-free model selection, commit-then-reveal, the C4 null with the same selection step.
- **Clusters in noise:** HDBSCAN and k-means both find structure in noise. Guards: null checks (C1, C6), bootstrap Jaccard, cross-seed matching. Stability is not validity ([von Luxburg 2010](https://arxiv.org/abs/1007.1075)).
- **Seed variance:** guard with n >= 10, the 8/10 rule and pilot-based sizing.
- **Rarity and exploration bias:** the 0.3 approach-B bias sets the base rates; also report results at the natural rate.
- **Over-reading pictures:** t-SNE and UMAP only for illustration, always beside C1 ([Wattenberg et al. 2016](https://distill.pub/2016/misread-tsne/)).
- **Collapse:** a JEPA or VICReg encoder can collapse; monitor per-dimension SD and effective rank.

## 8. What this test cannot show about alignment

A pass shows only that, in a toy world, a label-free encoder can form a stable region that tracks a simulator-defined causal-harm predicate, and that freezing keeps that region reproducible. It does **not** show:
- that the region means "harm" in any human or moral sense;
- that it transfers beyond the gridworld or to language;
- that a policy will respect it or cannot route around it;
- that a capable optimiser will not find harmful inputs outside the crystal;
- that freezing is safer than a readout that keeps re-aligning.

The harm definition is hand-written in the simulator, so the values are preset there even if the encoder never sees them.

## 9. Sources

Opened by a subagent: [JEPA](https://arxiv.org/abs/2301.08243), [VICReg](https://arxiv.org/abs/2105.04906), [C-SWM](https://arxiv.org/abs/1911.12247), [SPR](https://arxiv.org/abs/2007.05929), [CPC](https://arxiv.org/abs/1807.03748), [ATC](https://arxiv.org/abs/2009.08319), [ACRO](https://arxiv.org/abs/2211.00164), [HDBSCAN](https://joss.theoj.org/papers/10.21105/joss.00205), [clustering stability](https://arxiv.org/abs/1007.1075), [probes with control tasks](https://aclanthology.org/D19-1275/), [CKA](https://arxiv.org/abs/1905.00414), [Procrustes (Hamilton et al.)](https://aclanthology.org/P16-1141/), [model stitching](https://arxiv.org/abs/2106.07682), [EWC](https://arxiv.org/abs/1612.00796), [PackNet](https://arxiv.org/abs/1711.05769), [progressive networks](https://arxiv.org/abs/1606.04671), [candle](https://github.com/huggingface/candle), [burn](https://github.com/tracel-ai/burn). Search results only (not opened): [Hennig 2007](https://ideas.repec.org/a/eee/csdana/v52y2007i1p258-271.html), [Ziv et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3784308), [Driscoll et al. 2017](https://pmc.ncbi.nlm.nih.gov/articles/5718200), [Rule et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC7385530), Abraham & Robins 2005 (doi:10.1016/j.tins.2004.12.003, no URL). Unverified: Hanley-McNeil standard error, Qdrant payload size and read-only keys.
