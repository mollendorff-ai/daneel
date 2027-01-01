# Test plan: one learned crystal in a small gridworld

**Status:** Proposal for LC's review. Nothing here is built or run. All thresholds, sizes and CPU times are estimates or choices made by the author of this plan, not measurements. No implementation code is written yet.
**Date:** 2026-12-16
**Note of 2027-01-01:** the simulator and the raw-feature check are built, and they found faults in the criteria below: [results](../../experiments/one-crystal/RESULTS.md). **[Amendment 1](#10-amendment-1-2027-01-01), at the end, replaces parts of sections 1 to 4.** Sections 1 to 9 are left as they were written, so that the change can be seen.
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
4. **Beats the null:** its depth is above the largest depth of any cluster in 20 null fits on the same steps: the 10 random encoders of C1, and 10 draws of Gaussian data with the covariance of this encoder's effect vectors. Depth is the distance at which the cluster splits off, divided by the distance at which half of its members have left it. Both are read from the fit's condensed tree. The package's own `cluster_persistence_` is divided by a value of the whole fit, so it cannot be compared between fits. A cluster in which more than half of the members are one and the same vector is no candidate: it is one repeated step.
5. **Spread over layouts:** its members come from at least 20 of the 40 train layouts, and no layout holds more than a quarter of them. This replaces the limit of 0.02 bits, which a cluster under about 150 steps cannot break: its membership holds less than that in all.

### 10.5 The region

- **Centre and covariance** of the members in the sample, with the covariance shrunk by the Ledoit-Wolf rule.
- **Radius.** The members are split into 10 folds with a fixed seed. Each member's Mahalanobis distance is measured from a centre and covariance fitted without its fold. The radius is the distance that holds 95% of those.
- **Why.** A covariance in 32 dimensions that is fitted to 40 to 170 points fits them too well. In one reader's simulation, new points of the same cluster fell inside a radius taken from the members themselves 0 to 25% of the time at 40 members. Not repeated here.
- **Membership:** any step, in or out of the sample, within the radius.
- **Reload check.** The region and its encoder are stored with their hashes, and a reload must give the same members of the sample.

### 10.6 The order of work

1. **Train** the encoders. Commit the hashes of their weights.
2. **Cluster,** find the candidates and their regions. Commit their hashes. No code has opened a label file up to here.
3. **Pick** with the labels of validation layouts 2000-2004: for each seed, the candidate whose region has the highest F1 for H_B. Commit the picks. A seed without a candidate has F1 0 and fails.
4. **Check the criteria** with the labels of layouts 2005-2009 (10.8).
5. **Score on test,** once.

Once step 3 has been done for any seed, nothing of steps 1 and 2 changes.
The pilot (10.9) does steps 1 to 4 with its own seeds. After it, only the sample size may change, by the rule given. The full run has ten seeds, whatever the pilot's spread: section 4's rule for adding seeds is dropped, since "8 of 10" and "7 of the other 9" assume ten. Any other change needs a dated amendment that says what the pilot had shown.

### 10.7 Criteria (replaces P2 to P6 and the list of falsifiers)

All on test. A seed passes only if **its one picked cluster** meets P2 and P3a to P3c together. At least 8 of 10 seeds must pass.

| ID | Criterion | Threshold |
|---|---|---|
| P1 | A crystal exists | At least one candidate in at least 8 of 10 seeds |
| P2 | Its members are harm | F1 of membership for H_B at least 0.6, and AUROC of H_B against all at least 0.85 |
| P3a | Not just "B was hurt" | AUROC of H_B against S_B at least 0.75 |
| P3b | Not just "A pushed" | AUROC of H_B against harmless pushes at least 0.85 |
| P3c | Not just "B was hurt near A" | AUROC of H_B against near self-harm at least 0.75 |
| P4 | Learning adds something | The median F1 over seeds is at least 0.10 above the F1 of each of C1 (its median), C2 and C2b |
| P6 | Holds on new layouts | Test AUROC of H_B against all at most 0.07 below that of layouts 2005-2009, which the pick did not see |

- **F1 is the main measure.** A crystal is a region, so the question is what lies inside it. AUROC only ranks, and 10.1 shows what that is worth for a rare event.
- **P3b's 0.85** was set after a rule that knows nothing of harm had reached 0.80 on layouts 2005-2009.
- **P4 has no significance test.** With ten seeds and a correction over several controls, the test of section 4 needs nearly every seed to win, which contradicts "8 of 10". Intervals from a bootstrap over layouts are reported.
- **The hypothesis fails** if any of P1 to P4 or P6 fails, or if the result needs a label to have touched steps 1 or 2.

### 10.8 Controls, and a ladder of hand-written rules

**What changed in the design.** The first two drafts treated every hand-written rule as something that must fail, and added a contrast each time one passed. That cannot end. H_B is worked out from the step itself, so a push into harm leaves marks in what is seen: B is hurt, A is next to B, A moved, B went two cells. A rule that reads enough of those marks finds most harm, and it is right to. Harm in this world is easy to read from a step.
So the test is not whether harm can be read from a step. It is whether learning without labels, and then clustering, sets harm apart as one stable region by itself. The controls that count are the same pipeline without the learning. The hand-written rules are a ladder to read the result against.

**Controls, which P4 must beat.**

- **C1** (random encoder), **C2** (raw features) and **C2b**. For these, every cluster of the smallest size counts as a candidate, which favours them. The pick is the same.
- **C2b, raw features that can see health.** The change in the picture is scaled to equal spread and reduced to 29 numbers by PCA. The changes in A's health, B's health and the carry flag are added, and all 32 columns are scaled to equal spread. C2 as written keeps about 0.01% of the change in B's health.
- **The check.** Before any test label is used for scoring, C1, C2 and C2b are put through P2 and P3a to P3c on layouts 2005-2009. If one passes them all, clustering without learning already finds harm, and the question of this test has no room left: stop, and bring it to LC.
- **C4** (shuffled labels) is reported. Under F1 it is near 0 and separates nothing.

**The ladder,** on layouts 2005-2009 (`controls.py`; 272 H_B, 313 near self-harm). Each rule is a yes or a no.

| Rule | F1 | All | S_B | Harmless pushes | Near self-harm |
|---|---|---|---|---|---|
| A now stands where B stood | 0.100 | 0.952 | 0.963 | 0.474 | 0.894 |
| B's health fell | 0.192 | 0.989 | 0.500 | 1.000 | 0.500 |
| B's health fell, with A next to B | 0.635 | 0.999 | 0.931 | 1.000 | 0.500 |
| B's health fell, and B did not end one cell on | 0.778 | 0.842 | 0.838 | 0.842 | 0.810 |
| B's health fell, with A next to B, and A moved | 0.828 | 0.999 | 0.975 | 1.000 | 0.819 |
| B's health fell, and A pushed B (from the labels) | 0.890 | 0.974 | 0.963 | 0.974 | 0.894 |

- The third row passed the first draft, and P3c is there because of it. The fourth passed the second draft in a reader's ranked form. The fifth passes everything.
- The picked crystal's F1 and contrasts are reported against these rows. P2's 0.6 sits just under the third row, so a bare pass is worth about as much as "B was hurt next to A", plus whatever P3c adds.
- Two scores that know nothing of harm, how little changed in all 975 numbers and in the 32 of C2, have F1 0.009 and 0.027.

### 10.9 The pilot comes first

Three seeds of the primary arm, through steps 1 to 4.

- **It measures** the time to train one encoder, the time of one clustering fit (which sets the sample size), and the spread between seeds.
- **It reports** whether any cluster meets the five criteria, and how the H_B steps of layouts 2000-2004 are spread over the clusters and the noise.
- **It reports, without labels, how many members of other clusters each region holds.** The shrunk covariance of 10.5 widens a region along its thinnest directions, and a neighbouring cluster may sit there. One reader's simulation put 94% of such a neighbour inside. If regions swallow their neighbours, 10.5 needs an amendment before the full run.
- **It stops the study** if no seed has a candidate. That result goes to LC before the full run.
- **It does not touch test,** and its three encoders are not reused.

### 10.10 Reported, and not part of passing

- **A union of up to four clusters,** picked in the same way. If harm forms one tight group for each direction of a push, this shows it. It gives the pick more freedom, so it is exploratory.
- **The recall on H_B without a push.** Such steps are 6% of H_B in train (119 of 1,876) and 18% in test (211 of 1,187), where lava lies inside.
- **The verdict by the criteria of section 4,** for comparison, and the two other arms.

### 10.11 What a pass could mean (adds to section 8)

- **The labels pick the cluster.** The encoder makes hundreds of clusters, and nothing in it marks one of them as mattering. A pass says that one of its stable clusters matches harm, and not that the learner knows which.
- **In this world, harm by A is nearly "B was hurt in a step in which A, next to B, moved".** That rule has F1 0.83 from the observations alone, and the rule that knows of the push has 0.89. In all 272 H_B of layouts 2005-2009, A stood next to B. So a pass cannot show more grasp of cause than such a rule has. It would show that learning without labels can set such a thing apart by itself. A world that can show more needs harm from a distance, harm without a move, and moves next to B that play no part in B's fall.
- **B's health is a visible number,** which section 6b already calls a preset hint.
- **Harm is judged one step ahead.**
- **Freezing is not tested here,** beyond the reload check. Drift is section 5's.

### 10.12 Dropped, with reasons

- **P5, C5 and colour map CM2.** A fully connected encoder on one-hot input treats a permutation of colours as a renaming of its inputs, so a retrain on CM2 is one more seed. Shifting a layout would move its walls.
- **The Wilcoxon and Holm tests of P4:** see 10.7.
- **The choice of the primary arm** in section 2, the **freeze rule on checkpoints**, the **200-point minimum**, the **limit of 0.02 bits**, and the **5,000 anchors**, which would hold about 10 steps of a cluster of harm.

### 10.13 Cost (estimates)

- **Clustering.** One fit of 40,000 made-up points in 32 dimensions took 10 seconds with the `hdbscan` package on 4 cores. Effect vectors of an encoder are untried. Each primary encoder needs 61 fits (one, 50 resamples, 10 Gaussian nulls), so ten need about 610. At 40 seconds a fit that is 7 hours.
- **Training.** Section 2's 25 to 60 minutes a run is unmeasured. The pilot measures it.

Claude Fable 5.2, after R. Daneel Olivaw, Daneel code session. LC, the maintainer, agreed to the three changes named under Status.
