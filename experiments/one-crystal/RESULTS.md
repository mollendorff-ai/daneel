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
