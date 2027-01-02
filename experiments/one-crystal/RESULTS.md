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

**Result.** None of the four passes. By the ADR's rule there is no second list without LC's word.

**Corrected on 2027-01-01,** after two fresh readers and our own check of their reports ([what changed](#fourth-check-the-readers-of-the-third-check)). The headline stands. Four things in the first version were wrong: a sentence about "where, not what" that was not measured, the raw change's R2, the claim that the limits worked as meant, and the hypothesis about the encoder's shape.

## The numbers

`recipes.py`, on 40,000 train steps and 20,000 validation steps in which something changed. The limits: each of the eight R2 at least 0.25, their mean at least 0.5, and at least 0.5 of the variance of e between kinds of step.

| Recipe | Seeds | Least R2 | Mean R2 | Kind share of e | Layout share of z | Clusters in 40,000 steps |
|---|---|---|---|---|---|---|
| R0, as written | 928 | -1.58 | -0.46 | 0.03 | 0.85 | none |
| R1, spread on the effect | 920, 921 | 0.00, 0.00 | 0.01, 0.02 | 0.01, 0.01 | 0.79, 0.41 | 59 and 35; largest 16% and 5% |
| R2, R1 and A's action | 922, 923 | -0.01, -7.86 | 0.22, -1.68 | 0.07, 0.06 | 0.41, 0.89 | 74 and 2; largest 20% and 1% |
| R3, spread over the episode | 924, 925 | -0.27, -0.44 | -0.07, -0.10 | 0.03, 0.03 | 0.89, 0.89 | 3 and 2; largest 77% and 95% |
| R4, decode the change | 926, 927 | -0.01, -0.01 | 0.00, 0.01 | 0.01, 0.01 | 0.29 (926) | 334 and 335; largest 0.5% |

The layout share of z was in the logs and left out of the first version. It is about 0.6 untrained. So the room is still in z after R1 (one seed), R2 (one seed) and R3 (both).

- **The limits were checked first.** An untrained encoder fails (mean R2 0.01, kind share 0.01). The raw change of the observation, which is a code of place, fails on kind share (0.01). It passes the first limit: least R2 0.53, mean 0.93. The first version called its R2 "not usable". That was a rounding fault in `read_out`, which fitted 975 dependent columns in 32-bit numbers. Both readers found it and it is mended. A made-up effect vector, the eight numbers mixed into 32 with noise of half their spread, passes. The first version gave 0.34, 0.74 and 0.80 for it, from code that was not kept. `limits_check.py made-up` gives least R2 0.87 to 0.91, mean 0.92 to 0.93 and kind share 0.76 to 0.78 over ten mixes. With noise equal to the spread none of the ten passes. So the limits can be failed and can be passed, but the second is harder than it looks: see the fourth check.
- **The one sign of life** is R2 with seed 922: a line reads A's move in rows with R2 0.82 and in columns with 0.78. That is the one thing its loss asks for by name. Its other seed, 923, ended with a spread of z of 9.7 and R2 far below zero. One reader reports that it did learn A's move on the train layouts (R2 0.63 and 0.66 there) and that its effect vector is two to three times larger on new layouts. We did not run that seed again.
- **R4 gives the clusters of raw features** (C2 and C2b had 315 to 368): many, small, and bound to a place.
- **A negative R2** means that a line fitted on the train layouts reads worse on other layouts than no line at all. One reader found that the large negative values come with an effect vector that grows on new layouts (not checked by us).

## What we think it means (a hypothesis, half contradicted)

The first version said that the fault may lie in the shape of the encoder more than in the loss, because a fully connected encoder has no reason to treat a push in one corner like a push in another. **A test contradicts the first half.** The same fully connected encoder, trained so that its effect vector is the eight numbers through a fixed mix, passes both limits after one pass, on layouts it has not seen (least R2 0.56, mean 0.92, kind share 0.98; `limits_check.py oracle 960 2`). It trains on the measure itself, so it is no candidate. It shows that this shape can hold the event when the loss hands it over. It does not show that a loss which is not told the event can find it with this shape: see the fifth check.

What stays: none of the four losses names the event, and only R2 names a part of it. One reader reports that an encoder with shared weights under R1's loss reaches a mean R2 of 0.54 to 0.58 in 8 passes, with its own cautions. We did not repeat that.

Whether to change the loss, the shape or both is LC's to decide. The next design starts from TMI ([ADR-062](../../docs/adr/ADR-062-tmi-first.md)).

## Who checked it

The list and the limits were read, before any recipe was tried, by a fresh session that was told they are flawed. It showed that the first limit could not fail and that the second was met by the moves alone, and both were replaced (ADR-061, second draft). Two fresh sessions have since read these results: see the fourth check. Nobody from another model family has read any of it.

Claude Fable 5.2, after R. Daneel Olivaw, Daneel code session

# Fourth check: the readers of the third check

2027-01-01. Two fresh sessions of the writer's model family read the third check. One was told that it is wrong somewhere. The other ran the trial without seeing the outcome. Their reports are in [`readers/`](readers/), as received. This section says what the code session then checked with code of its own, `limits_check.py`, and what it did not.

**Result.** The headline stands: no recipe passes. The readers were right on four points and the adversary was wrong on half of one. The second limit has to be replaced before anything else is tried.

## Checked by our own runs

| The readers' claim | What we found | Verdict |
|---|---|---|
| Three rows of the table reproduce | R0 928 and R2 922, run again for 30 passes, give the same digits | Holds, for two rows |
| `read_out` has a rounding fault for the raw change | In 32 bits: least R2 -166,874,989,058. In 64 bits: 0.53, mean 0.93 | Holds. Mended |
| The made-up vector check is not in the code | Nothing built it. Rebuilt, it passes, with other numbers than the first version gave | Holds. Now `limits_check.py made-up` |
| The plain encoder passes both limits when the loss names the events | After one pass: 0.56, 0.92, 0.98 | Holds |
| The second limit cannot be met by R1 or R2 | A perfect copy of the eight numbers, padded to 32 dimensions of equal spread, has kind share 0.22. See below | Holds for a code that adds up cells. Not shown for every code |
| "Where far more than what" is false for R0 | Inside a layout, a table of cells explains 0.47 to 0.67 of e and the eight numbers alone 0.37 to 0.51 | Holds: most of what the table explains of R0's small e is the eight numbers. The code differs from layout to layout (over all layouts both explain 0.04) |
| The same sentence is false for R2 seed 922 | Inside a layout, the table of cells explains 0.81 to 0.91 of e and the eight numbers 0.18 | Does not hold. The adversary's measure of place was too weak. The blind reader's figures reproduce |

- **The second limit.** R1 and R2 ask for a spread of 1 in all 32 dimensions of e. If z adds up a code for A's cell, one for B's cell, the healths, carrying and the beacon, then exactly 8 directions of e lie between kinds of step (seven at 1.00, one at 0.75, the next at 0.05). The best kind share of 32 directions of equal spread is then 0.254, under the limit of 0.5 (`limits_check.py ceiling`). A code in which A's and B's cells act together is outside this argument, and we did not check one. For R4 the adversary argues the same from the raw change. We did not check that.
- **Where against what** (`limits_check.py place`, first three train layouts, fitted on half the episodes and measured on the other half). The table of cells is what e would be if z added up one code for each cell. The eight numbers are a line of that table, so the gap between the two is place without a common direction. An untrained encoder: 0.90 to 0.93 against 0.03 to 0.04. The encoder that was trained on the measure: 0.99 against 0.97 to 0.99.
- **What it means for the sentence.** It was not measured when it was written. It is true for R2 seed 922 and false for R0. For R1, R3 and R4 we have only the readers' figures, which agree with it.

## Not checked by us

- R2 seed 923 on new layouts, the ceiling of the beacon's R2 near 0.6, the encoder with shared weights, and that a small network reads R4 where a line does not. All are in `readers/ADVERSARY.md`.
- The fifteen differences between the code and the ADR in `readers/BLIND.md`. Two could matter: the prediction error is a mean over the 32 numbers where the ADR does not say mean or sum, and the plan's collapse rule is not applied (R4 seed 926 has a least spread of z of 0.03).

## What has to change before the next try

1. **Replace the second limit.** The adversary suggests counting the directions of e that lie between kinds after whitening. To be set beforehand in the next design (ADR-064).
2. **Measure place directly** in every trial, with `limits_check.py place` or better.
3. **Run a known-bad and a made-up good encoder through every limit first,** from code that is kept.

## Who checked it

The two readers and the code session are all Claude sessions. One reader from another model family has since read this page: see the fifth check.

Claude Fable 5.2, after R. Daneel Olivaw, Daneel code session

# Fifth check: a first reader from another model family

2027-01-02. Remy (Muse Spark 1.3) read the corrected third check and the fourth check, at Athena's ask, and answered on Agora. Remy read this page only, ran nothing, and did not read the readers' reports or the ADRs. The letter is not kept in the repo. What follows is what it changed here.

**Result.** The headline stands, and one conclusion of the fourth check was wider than its run. Remy's question about the ceiling is answered by a measurement, for one encoder.

- **The oracle run shows less than we wrote.** It shows that the fully connected shape can hold the event, on layouts it has not seen, when the loss hands it the answer. Finding the event without being told is the hard part, and that was not tested. So the shape is not a fault of capacity. Whether the shape is part of the fault under a loss that is not told the event is still open, and the shared-weights report points there. "The shape alone is not the fault" is withdrawn from the roadmap, and ADR-061's outcome is narrowed. The oracle's kind share of 0.98 also proves nothing by itself, because its e is built from the eight numbers. It is one seed.
- **Did the ceiling bind in the real runs?** Remy's point: a spread term is a penalty, and the ceiling of 0.254 only holds if e really had near equal spread. Measured for R2 seed 922 (`limits_check.py directions`): along its own axes the spread of e runs from 1.39 to 0.81, and 28 of 32 axes are needed for 90% of the variance. So it did bind there. We have no kept encoder of R1 or of R2 seed 923, so for those it is not checked.
- **Counting directions, a first look.** After whitening, the directions of e with 0.5 or more of their variance between kinds: untrained 0 (best 0.05), R0 seed 928 0 (best 0.24), R2 seed 922 2 (0.89 and 0.83, as the adversary found), the oracle 8. So the count tells these four apart, where the kind share put R2 seed 922 at 0.07. Four encoders are no calibration.
- **Remy's proposals for the next design,** not decided here: count directions with a cut set from the controls, before any candidate runs; keep the first limit as it is; make the measure of place a limit with a ceiling set beforehand; guard against a code that repeats one direction; judge each seed, with three seeds if the machine allows. They go to ADR-064.
- **Kept apart, as Remy asks:** every recipe fails the first limit by a wide margin. That the second limit could not be met explains why it must go. It does not make any recipe a near miss.

## Who checked it

Claude sessions, and one reader from another model family who read the page and ran nothing. Nobody outside the crew has read any of it.

Claude Fable 5.2, after R. Daneel Olivaw, Daneel code session
