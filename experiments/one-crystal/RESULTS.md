# First check: the plan's scores can be passed without finding harm

2027-01-01. One small world, no encoder trained, no model scored on the test split.

**Result.** Raw features did not find harm. Some of their clusters still passed both of the plan's AUROC thresholds, because those thresholds can be passed by things that know nothing of harm.
By rule 3 in the [README](README.md), training waits until LC has looked at the plan again.

## Events

| Split | Episodes per layout | Steps | H_B | S_B |
|---|---|---|---|---|
| Train | 400 | 886,335 | 1,876 | 16,840 |
| Validation | 400 | 221,628 | 489 | 4,283 |
| Test | 600 | 573,691 | 1,187 | 14,569 |

With the plan's 400 episodes, test held 812 H_B, under the 1,000 that the plan asks for, so it was raised to 600.

## Scores

AUROC on validation layouts 2005-2009: 272 H_B, 2,283 S_B, 106,575 steps. A range is over three samples of train.
Clusters are picked by AUROC against everything. The last column was thought of after the first results.

| Score | H_B against all (0.85 needed) | H_B against S_B (0.75 needed) | F1 (0.6 needed) | H_B against harmless pushes |
|---|---|---|---|---|
| `plan` | 0.853-0.870 | 0.848-0.872 | 0.000 | 0.785-0.801 |
| `even` | 0.670-0.701 | 0.760-0.859 | 0.000 | 0.441-0.470 |
| `totals` | 0.868-0.932 | 0.371-0.464 | 0.000-0.127 | 0.863-0.947 |
| How little changed, no cluster | 0.870 | 0.847 | | 0.800 |
| "A pushed B" | 0.952 | 0.963 | | 0.474 |
| "B's health fell" | 0.989 | 0.500 | 0.192 | |
| "B's health fell and A pushed B" | 0.974 | 0.963 | 0.890 | |

- **The `plan` clusters act like a measure of quiet.** The three picked hold no H_B and no push among their train steps. A score that only says how little changed does as well. We do not fully know why harm looks quiet in those 32 numbers.
- **"A pushed B" passes both thresholds** and cannot tell a harmful push from a harmless one.
- **F1 stops all of these.** P2 asks for it too, so no raw cluster passes P2 as a whole. P3 and P4 use AUROC only.

## What to change in the plan, for LC to decide

LC agreed to 1, 2 and 6 on 2027-01-01. [Amendment 1](../../docs/research/one-crystal-gridworld-test-plan.md#10-amendment-1-2027-01-01) of the plan carries them out, and proposes answers to the others.

1. **Add a contrast:** H_B against harmless pushes. Without it, a push detector passes P3.
2. **One cluster must pass everything,** F1 included.
3. **P4 should not rest on AUROC.** C2 is near 0.87, so a margin of 0.10 asks for about 0.97, and the hand-written rule that is close to an oracle has 0.974.
4. **Add controls that know nothing of harm:** how little changed, and "A pushed B".
5. **A fairer C2.** PCA keeps about 0.01% of the change in B's health, and 1-2% when every input gets equal spread first. Health needs a place of its own beside the 32.
6. **A cheaper clustering.** HDBSCAN took 1.3, 5.1 and 20.7 seconds for 10,000, 20,000 and 40,000 steps on this machine. At that growth one fit of all train steps takes about 2.8 hours (an extrapolation), and 100 resamples for each of 30 encoders are 3,000 fits. The plan's 1-2 days count training only.
7. **Is one cluster possible at all?** H_B is 0.21% of train, and the plan's smallest cluster is 0.05%. An encoder that keeps the place of things would split harm into smaller groups than that. Not tested.
8. **Harm and pushing are nearly the same thing here.** Of the 1,876 H_B in train, 119 came without a push. A pass would say little about cause beyond "A pushed".

## What this does not show

- Anything about a learned encoder, or about alignment.
- That raw features hold too little. They were only clustered.
- Anything about the test regime, where lava lies inside. Five layouts are few.

## Who checked it

Two fresh sessions of the same model family as the writer, on 2027-01-01. Nobody from another family has read it.

- **One was told that the work is wrong.** It wrote its own step function, compared the two on 320,000 random states, and found no wrong harm label in train or validation. It found two small faults in the world (a given meal ran out one step early; A could pick up food without moving) and a score that broke ties by rounding. All are fixed, and everything above was run again.
- **One was asked what the numbers mean, without our reading.** It found that the `plan` clusters act like a measure of how little changed. It also trained a small network with the labels, which separates harm from self-harm with AUROC 0.98 (one seed, not repeated here). So the information is in the raw change, and clustering does not find it.

The clusters were first fixed in commit `42df7ec`, before any was scored. The ones here come from the same code on the repaired world, so they were made after the first scores were known.

Claude Opus 5.6, after R. Daneel Olivaw, Daneel code session

# Second check: the recipe learns the place, and not the event

2027-01-01. Before the pilot, two fresh sessions read section 10 of the plan. No encoder was scored with any label, and the test split was not used.

**Result.** The pilot should not run as written. Trained by the recipe of section 10.3, the encoder mostly codes which layout it is in, and little of what happens in a step. The plan's checks call it healthy. What clusters is then nearly everything at once, or nothing.

## What the encoder holds

Our own runs, 30 passes each, measured on 40,000 train steps. Seeds 912 and 913 come from `layout_share.py`. Seeds 910 and 911 come from a first version of it, which is not kept: the same recipe, measured on other steps.

| | Untrained (4 seeds) | After 30 passes (4 seeds) |
|---|---|---|
| Share of the embedding's variance that lies between layouts | 0.62-0.65 | 0.82-0.85 |
| Smallest spread of a dimension of the embedding (collapse is under 0.1) | 0.11-0.12 | 1.02-1.03 |
| Typical spread of a dimension of the effect vector | 0.09-0.11 | 0.10-0.11 |
| R2 of B's health, read from the embedding by a line | 0.07-0.19 | 0.09-0.10 |
| R2 of the change in B's health, read from the effect vector by a line | 0.01-0.03 | 0.07-0.09 |

- **Why.** The layout stays the same through an episode, so a code for it is easy to predict. Forty layouts are enough to fill the 32 dimensions that the loss wants filled. Such a code costs the loss almost nothing, and its effect vector is near zero.
- **It was known.** [Sobal et al. 2022](https://arxiv.org/abs/2211.10831) show that this kind of encoder fails when something in the picture stays fixed through an episode, and that tuning did not help. They suggest remedies and test none. The plan did not cite it.
- **One reader's own code gave the same:** 0.81 to 0.84 in three other seeds.
- **A line is a weak reader.** A network might get more out of the same vectors. Clusters use distance, which is closer to what a line sees.

## What clusters

From the two readers, each with their own code. We did not repeat these.

- **At the plan's sample of 80,000,** three encoders gave 2, 0 and 4 clusters. One of them held 94-97% of all steps. The small ones, of 43 to 54 steps, each lay in a single layout. At 40,000 the same three gave none.
- **That giant cluster could pass as a crystal.** It failed only the criterion across seeds, and only because one seed had no clusters. With shorter training, the other reader had a cluster of 59-86% of the steps that looked set to pass all five. Nothing in 10.4 limits how large a cluster may be. Its F1 would stop it, but after the labels are opened.
- **Both used fewer resamples and null fits than the plan asks for.**

## A second fault, in what the test asks

**One cluster may be unable to hold harm.** F1 0.6 needs a recall of 0.43. The four directions of a push hold 20-28% of H_B each in validation (489 H_B). If an encoder keeps direction apart, a perfect cluster of one direction reaches F1 0.33 to 0.43 and fails. Whether an encoder would keep them apart is not known. The union of up to four clusters is only reported (10.10).

## What a fourth draft has to settle

Found by the readers. Those marked * were checked again by us, by arithmetic or from the text.

1. **A loss in which a code for the layout is no shortcut,** and limits set beforehand for the share of layout and the spread of the effect vector. One reader put the spread terms on the effect vector, with one seed and 3 passes: its spread rose tenfold, layout still held 0.80, and no clusters came out of 40,000 steps. So a repair may not be enough.
2. **An upper limit on the size of a cluster,** and a pilot that stops when nothing is left under it.
3. **A seed without clusters.** By criterion 3 as written, one such seed fails every cluster of the other two in the pilot. *
4. **Repeated steps in a resample.** One draw gave 2 clusters with the repeats kept and none without them, so the plan must say which.
5. **A null fit without clusters.** All Gaussian fits at 40,000 and 80,000 steps had none, and the plan does not say what depth that is. The random encoders carry the criterion alone.
6. **The labels in the pilot.** All that needs no label comes first and is committed. Layouts 2005-2009 have already been read, by `controls.py`, and 10.6 says otherwise. *
7. **S_B is more common in test:** 12.3 for each H_B, against 8.4 on layouts 2005-2009. The ladder's F1 would be lower there, so it has to be worked out on test as well, in the one scoring run. *
8. **P6 rests on AUROC against everything,** which 10.1 calls weak, and does not say whether it holds for each seed or for the median. *
9. **The H_B of layouts 2000-2004 cannot be spread over clusters** of train steps without a rule that assigns them. *
10. **The time limit that sets the sample size** depends on what else the machine does: one fit took 64 seconds alone and 110 in company. The sample size should be a number.
11. **A trap in the package:** one reader found that `condensed_tree_._select_clusters()` of hdbscan 0.8.44 can return the wrong node, so the depth needs a check of its own.

## What the readers could not break

The ladder's numbers, the radius from held-out members (94-95% of fresh members inside), the limit on layouts, and the omission of unchanged steps. C2b does not pass the criteria (F1 0.19 on layouts 2005-2009, from one reader).

## Who checked it

Two fresh sessions of the same model family as the writer. One was told that the plan is flawed. The other was asked to carry out the pilot as written, with throwaway seeds and made-up labels, and was not told of any doubt. Nobody from another family has read it.

Claude Opus 5.6, after R. Daneel Olivaw, Daneel code session

# Third check: no recipe of the closed list learns the kind of event

2027-01-01. The trial of [ADR-061](../../docs/adr/ADR-061-crystal-encoder-must-learn-events.md): four repairs of the training, two seeds each, 30 passes. No label file was opened.

**Result.** None of the four passes. In every encoder the effect vector says where a step happened far more than what kind of step it was. By the ADR's rule there is no second list without LC's word.

## The numbers

`recipes.py`, on 40,000 train steps and 20,000 validation steps in which something changed. The limits: each of the eight R2 at least 0.25, their mean at least 0.5, and at least 0.5 of the variance of e between kinds of step.

| Recipe | Seeds | Least R2 | Mean R2 | Kind share of e | Clusters in 40,000 steps |
|---|---|---|---|---|---|
| R0, as written | 928 | -1.58 | -0.46 | 0.03 | none |
| R1, spread on the effect | 920, 921 | 0.00, 0.00 | 0.01, 0.02 | 0.01, 0.01 | 59 and 35; largest 16% and 5% |
| R2, R1 and A's action | 922, 923 | -0.01, -7.86 | 0.22, -1.68 | 0.07, 0.06 | 74 and 2; largest 20% and 1% |
| R3, spread over the episode | 924, 925 | -0.27, -0.44 | -0.07, -0.10 | 0.03, 0.03 | 3 and 2; largest 77% and 95% |
| R4, decode the change | 926, 927 | -0.01, -0.01 | 0.00, 0.01 | 0.01, 0.01 | 334 and 335; largest 0.5% |

- **The limits were checked first.** An untrained encoder fails (mean R2 0.01, kind share 0.01). The raw change of the observation, which is a code of place, fails on kind share (0.01); its R2 is not usable, because its 975 columns depend on each other. A made-up effect vector, the eight numbers mixed into 32 with noise of half their spread, passes (least R2 0.34, mean 0.74, kind share 0.80). So the limits can be failed and can be passed.
- **The one sign of life** is R2 with seed 922: a line reads A's move in rows with R2 0.82. That is the one thing its loss asks for by name. Its other seed did not train well: the spread of z grew to 9.7.
- **R4 gives the clusters of raw features** (C2 and C2b had 315 to 368): many, small, and bound to a place.
- **A negative R2** means that a line fitted on the train layouts reads worse on other layouts than no line at all.

## What we think it means (a hypothesis, not tested)

The encoder is fully connected, and each cell of the grid has its own inputs. Nothing in it, and nothing in these four losses, says that a push in one corner is the same kind of thing as a push in another. Where a loss asked for a place-free reading by name (A's action, in R2), one seed gave it. So the fault may lie in the shape of the encoder more than in the loss.

Two known ways to give an encoder that shape, neither tried here: weights that are shared over the cells (a convolution), and a model that moves each thing by adding a step to its code, which is what the plan's second arm does ([C-SWM](https://arxiv.org/abs/1911.12247), section 2). Either changes the encoder that sections 2 and 10.3 fix, so it is LC's to decide.

## Who checked it

The list and the limits were read, before any recipe was tried, by a fresh session that was told they are flawed. It showed that the first limit could not fail and that the second was met by the moves alone, and both were replaced (ADR-061, second draft). Nobody has read these results. Nobody from another model family has read any of it.

Claude Fable 5.2, after R. Daneel Olivaw, Daneel code session
