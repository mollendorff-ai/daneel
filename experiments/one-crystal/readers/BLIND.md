# Blind reader: the trial of ADR-061

No recipe passes. R1, R2, R3 and R4 each fail both limits on their first seed, and R1, R2 and R3 also on their second. The check of the limits came out as the ADR requires: R0, the untrained encoder and the raw change all fail, so the limits are not void. By the ADR's point 4, "no recipe passes" is the result, and it goes to LC.

Seven recipe runs finished: both seeds of R1, R2 and R3, and the first seed of R4. R4's second seed (927) was not run.

## The runs

Every training ran with 2 threads, one at a time.

| Recipe | Seed | Passes | Least R2 | Mean R2 | Kind share of e | Passes the limits | Clusters (as printed) |
|---|---|---|---|---|---|---|---|
| raw | none | none | -166874994985.529 | -20859374372.649 | 0.010 | fails | none printed for raw |
| untrained (run under the name R0) | 928 | 0 | -0.003 | 0.019 | 0.009 | fails | clusters 2, largest 21.5%, noise 78.4% |
| R0 | 928 | 30 | -1.577 | -0.455 | 0.033 | fails | clusters 0, largest 0.0%, noise 100.0% |
| R1 | 920 | 30 | 0.000 | 0.014 | 0.007 | fails | clusters 59, largest 15.6%, noise 76.8% |
| R1 | 921 | 30 | -0.002 | 0.020 | 0.013 | fails | clusters 35, largest 4.8%, noise 81.2% |
| R2 | 922 | 30 | -0.008 | 0.222 | 0.071 | fails | clusters 74, largest 20.1%, noise 59.8% |
| R2 | 923 | 30 | -7.864 | -1.683 | 0.062 | fails | clusters 2, largest 0.6%, noise 99.3% |
| R3 | 924 | 30 | -0.266 | -0.073 | 0.028 | fails | clusters 3, largest 77.4%, noise 22.5% |
| R3 | 925 | 30 | -0.443 | -0.098 | 0.027 | fails | clusters 2, largest 95.0%, noise 5.0% |
| R4 | 926 | 30 | -0.009 | -0.000 | 0.005 | fails | clusters 334, largest 0.5%, noise 56.3% |

The two R2 figures printed for raw are a rounding fault of the script and not a measure. See "The check of the limits".

Against the limits (each R2 at least 0.25, mean R2 at least 0.5, kind share at least 0.5): the best mean R2 is 0.222 and the best kind share is 0.071, both in R2 seed 922. No run meets any one of the three numbers.

## RESULT lines, copied exactly

```
RESULT raw fails | least R2 -166874994985.529 | mean R2 -20859374372.649 | kind share of e 0.010 | layout share of e 0.001 | least spread of e 0.000 | A rows 0.892 | A columns 0.953 | B rows 0.774 | B columns 0.637 | A health -0.505 | B health 0.585 | carry 1.000 | beacon -166874994985.529
RESULT R0 928 after 0 fails | clusters 2, largest 21.5%, noise 78.4% | least R2 -0.003 | mean R2 0.019 | kind share of e 0.009 | layout share of e 0.001 | least spread of e 0.087 | A rows 0.015 | A columns 0.016 | B rows 0.035 | B columns 0.015 | A health 0.010 | B health 0.020 | carry 0.041 | beacon -0.003 | layout share of z 0.597 | least spread of z 0.113
RESULT R0 928 after 30 fails | clusters 0, largest 0.0%, noise 100.0% | least R2 -1.577 | mean R2 -0.455 | kind share of e 0.033 | layout share of e 0.012 | least spread of e 0.082 | A rows -0.259 | A columns -0.025 | B rows -0.224 | B columns -0.269 | A health -0.105 | B health -0.279 | carry -1.577 | beacon -0.905 | layout share of z 0.846 | least spread of z 1.030
RESULT R1 920 after 30 fails | clusters 59, largest 15.6%, noise 76.8% | least R2 0.000 | mean R2 0.014 | kind share of e 0.007 | layout share of e 0.001 | least spread of e 1.115 | A rows 0.006 | A columns 0.005 | B rows 0.069 | B columns 0.013 | A health 0.000 | B health 0.006 | carry 0.012 | beacon 0.003 | layout share of z 0.787 | least spread of z 1.851
RESULT R1 921 after 30 fails | clusters 35, largest 4.8%, noise 81.2% | least R2 -0.002 | mean R2 0.020 | kind share of e 0.013 | layout share of e 0.001 | least spread of e 1.112 | A rows 0.064 | A columns 0.082 | B rows 0.005 | B columns 0.004 | A health 0.010 | B health -0.002 | carry -0.001 | beacon -0.002 | layout share of z 0.406 | least spread of z 1.535
RESULT R2 922 after 30 fails | clusters 74, largest 20.1%, noise 59.8% | least R2 -0.008 | mean R2 0.222 | kind share of e 0.071 | layout share of e 0.001 | least spread of e 1.096 | A rows 0.821 | A columns 0.784 | B rows 0.014 | B columns 0.018 | A health -0.008 | B health 0.133 | carry 0.010 | beacon -0.000 | layout share of z 0.406 | least spread of z 1.998
RESULT R2 923 after 30 fails | clusters 2, largest 0.6%, noise 99.3% | least R2 -7.864 | mean R2 -1.683 | kind share of e 0.062 | layout share of e 0.011 | least spread of e 1.091 | A rows -3.406 | A columns -7.864 | B rows -0.078 | B columns -0.049 | A health -0.055 | B health -0.294 | carry -1.334 | beacon -0.383 | layout share of z 0.893 | least spread of z 9.747
RESULT R3 924 after 30 fails | clusters 3, largest 77.4%, noise 22.5% | least R2 -0.266 | mean R2 -0.073 | kind share of e 0.028 | layout share of e 0.007 | least spread of e 0.639 | A rows -0.016 | A columns -0.034 | B rows -0.022 | B columns 0.004 | A health 0.003 | B health -0.024 | carry -0.266 | beacon -0.232 | layout share of z 0.891 | least spread of z 4.381
RESULT R3 925 after 30 fails | clusters 2, largest 95.0%, noise 5.0% | least R2 -0.443 | mean R2 -0.098 | kind share of e 0.027 | layout share of e 0.005 | least spread of e 0.642 | A rows -0.010 | A columns -0.004 | B rows -0.000 | B columns -0.065 | A health -0.019 | B health -0.075 | carry -0.168 | beacon -0.443 | layout share of z 0.888 | least spread of z 4.279
RESULT R4 926 after 30 fails | clusters 334, largest 0.5%, noise 56.3% | least R2 -0.009 | mean R2 -0.000 | kind share of e 0.005 | layout share of e 0.001 | least spread of e 0.034 | A rows -0.001 | A columns 0.000 | B rows 0.003 | B columns 0.011 | A health -0.005 | B health -0.009 | carry -0.001 | beacon -0.003 | layout share of z 0.290 | least spread of z 0.031
```

## The check of the limits

It came out as the ADR requires: R0 does not pass, so the limits are not void. One of the three checks fails for another reason than the script prints.

- **R0 fails both limits** (measured). All eight R2 are below zero on validation and the kind share is 0.033. The layout share of z is 0.846, which agrees with the ADR's 0.81 to 0.85.
- **The untrained encoder fails both** (measured). Every R2 is under 0.05 and the kind share is 0.009.
- **The raw change fails, but only on the kind share** (0.010, measured). The R2 figures printed for raw are wrong. `read_out` takes the mean away in 32-bit numbers. The 975 raw numbers are not independent, because the twelve numbers of a cell sum to zero, so the fit divides by rounding noise. With the same fit in 64-bit numbers (my own script, `work/datacheck.py`), raw gives A rows 0.974, A columns 0.977, B rows 0.981, B columns 0.983, A health 1.000, B health 1.000, carry 1.000 and beacon 0.528: least R2 0.528, mean R2 0.930. So raw passes "holds the event" and fails "the kind, not the place". That is what one expects of a code of place. It also means that the kind share is the only limit that stops a code of place.
- **The limits can be met** (calculated by me, not trained; `work/coordcode.py`). A hand-written code of eight numbers gives least R2 0.745, mean R2 0.968 and kind share 0.990. The eight are the rows and columns of A and B, both healths, carry, and whether a lit beacon is seen. So a linear code of the input can pass. Whether this network can learn one is not shown.

## My reading

**What the numbers say (measured by the script).** None of the four recipes brings the event into e in the form the limits ask for. Three things stand out. First, the kind share stays between 0.005 and 0.071 in every trained encoder. That is the level of the raw code of place (0.010) and of the untrained encoder (0.009). Second, only one of the eight numbers is ever read well: A's move in R2 seed 922 (0.821 and 0.784), the one thing that a loss names outright. B's move, both healths, carry and the beacon stay under 0.14 in every run. Third, R1 does what its loss says and no more: the least spread of e rises from 0.087 (untrained) to 1.1, and e still holds nothing of the eight.

**What the encoders hold instead (measured by my own scripts on the kept encoders, three layouts, one reader, not reviewed).** Inside one layout I fitted a table with one entry for each cell of A and one for each cell of B, plus six numbers of state, and tested it on other episodes of that layout. For e, this table explains 0.57 to 0.84 in R1 (both seeds), 0.81 to 0.91 in R2 seed 922 and 1.00 in R4. The four coordinates alone, which is what a code of direction would need, explain 0.01 to 0.04 of e in R1, 0.14 to 0.19 in R2 seed 922 and 0.00 in R4. So in R1, R2 seed 922 and R4 the effect vector is mostly "from which cell to which cell", and the code of each cell has no common direction: a step up from one cell and a step up from another give unrelated vectors. R4's code of cells is the same in all layouts. R1's and R2's differ from layout to layout. R4's clusters show the same: 334 clusters, 199 of them held to 90% by one kind, and most of the large ones hold one single cell of B. That is the split over places that the ADR foresaw for R4. R3 is different. In both seeds, inside a layout, 0.61 to 0.82 of z is read from the six slow numbers of state (healths, carry, beacon, food left). Its z is large (spread 4.3 to 6.2) and its layout share of z is 0.891 and 0.888, higher than R0's. Its e is smaller (spread 0.64 to 0.93), and the table of cells explains 0.22 to 0.63 of it.

**Three of the encoders do not carry over to new layouts (measured).** In R2 seed 923, a line reads A's move inside train with R2 0.629 and 0.659 (my fit, on held-out train steps). The same line gives -3.406 and -7.864 on validation. The variance of e on validation is 6.5 times that on train (267 against 41), and z has a spread of 10 to 13 in each dimension. R3 shows the same in smaller form in both seeds (variance of e 61 on validation against 18 on train, and 49 against 18). In both seeds of R1, in R2 seed 922 and in R4 the two are close. So the two seeds of R2 are not two samples of one behaviour: 922 holds A's move everywhere, and 923 only in the rooms it was trained on.

**The most likely reason (a guess, from reading the code).** The input is one number for each cell and colour, and the first layer has a separate column of weights for each. Nothing in the network says that two cells are neighbours. For e to be the same for every step up, the encoder must learn a code of coordinates, and no loss in the list asks for that. R1's spread term is met by any e that varies, and a code of place varies a great deal. R4's decoder needs the place. R3's term is met by anything that drifts through an episode. Only R2's reader asks for a direction, for A alone, and A's move is what appeared. The ADR's own warnings also held. Nothing pays for the rare changes: no R2 of a health is above 0.14. Nothing bounds z in R1 to R3: its least spread goes up to 9.7. In R4 the healths weigh too little: their R2 are -0.005 and -0.009. I did not test this guess. A test would be the same recipes on an encoder that shares its weights over the cells.

**What I would try next.** The list is closed, so each of these needs LC's word. First, a control that is not a candidate: train the same network to give the eight numbers from e directly. It shows whether this network can reach a passing code at all in 30 passes, and what a pass looks like in the clusters. Second, an encoder that knows the grid, for example a small convolution over the 9 by 9 cells, under R1 and R2. The measured fault is a code of cells without direction, and this goes at it. Third, a bound on z in R1 to R3, for example R0's spread term on z beside the new one on e. Fourth, more layouts in train: with 40, the layout share of z is still 0.79 to 0.89 in four of the seven recipe runs.

**What I would want checked before trusting this.**

- The rounding fault in `read_out` should be mended and raw run again. In 64-bit numbers it changes nothing to three decimals for the kept encoders and the untrained one. R0 was not kept and not rechecked.
- Each run was done once. I did not repeat a run to see whether the same seed gives the same numbers.
- The recipe runs went through my wrapper `work/keep.py`. It runs `recipes.py` unchanged and then saves the encoder. Raw, untrained and R0 were run with the plain command.
- My own measures are unreviewed scripts in `work/`, on three layouts.
- The verdict does not rest on them. It rests on the script's numbers, which miss the limits by a wide margin in every run.

## Differences between the code and the ADR

These agree, by my check: the sizes of the networks (printed), Adam at 0.001, batches of 1,024, tau 0.99, the weights 25, 25 and 1, e from the trained encoder on both sides, R3's step k drawn evenly from 1 to 8 and held inside the episode (checked on 200,000 steps), R4's target with health as 0 to 1 and the error summed over 975 numbers, no spread term in R4, the unchanged steps left in the batches (8.2% of train, measured), 40,000 and 20,000 steps drawn with a fixed seed, the fit on 20,000 train steps, R2 around the validation mean (checked against a direct fit), kinds of 20 or more, the beacon rule, and the three thresholds. No label file is opened.

The differences:

1. **`read_out` takes the mean away in 32-bit numbers.** This makes raw's printed R2 meaningless: beacon -166874994985.529 and A health -0.505, against 0.528 and 1.000 in 64-bit. It does not change raw's verdict, since the kind share fails anyway, but it changes which limit raw fails. For an encoder it could turn a pass into a fail, and only if a dimension of e were almost dead or doubled. It changed nothing in the runs that I could recheck, which are all but R0.
2. **The prediction error is a mean over the 32 numbers and the batch.** The ADR and section 10.3 say "squared error" with weight 25 and do not say mean or sum. A sum would weigh prediction 32 times more against the spread terms. This could change the outcome of R0 to R3. I cannot say in which direction, and I did not test it.
3. **R4's decoder has a LayerNorm after its hidden layer,** as has the predictor. The ADR says only 32 → 128 → 975. It is unlikely to turn R4's fail into a pass: R4 misses by the full width.
4. **The rule of both seeds, the recipe's score and "limits first" are not in the code.** The script judges one run. The reader applies the rest by hand. No effect on a single verdict.
5. **The plan's collapse rule is not applied** (a spread of z under 0.1 fails the seed). It is not among the ADR's limits. R4 seed 926 has a least spread of z of 0.031 on the train sample. If that rule still stands, R4 fails by it as well. It could turn a pass into a fail, never the other way.
6. **"Spread" is printed as the least of the 32, on the 40,000 train steps.** Section 10.3 measures it on validation. Reported only.
7. **The kind share adds up the variance over the 32 dimensions as they are,** so a wide dimension counts for more. The ADR does not say. With every dimension scaled to the same spread I get the same values to 0.001 for the kept encoders. It could matter for an encoder with very unequal dimensions.
8. **Each pass leaves out 575 steps,** the rest after 865 full batches of the shuffled order. No effect on a verdict.
9. **In R3, the last step of an episode is paired with itself** (1.8% of steps), so its difference is exactly zero. This follows the ADR's words. No effect on a verdict.
10. **R3 draws k from the same random source as the shuffle,** so R3 sees another order of batches than another recipe would with that seed. No effect on a verdict.
11. **No cluster fit and no z for raw.** The ADR asks for a fit "for each encoder", and raw is none. Reported only.
12. **The clustering is scikit-learn's HDBSCAN.** Section 10.4 names the `hdbscan` package. Reported only.
13. **The sample is drawn with seed 1,** a number that the script's own note keeps for the test. It is a seed for drawing steps, not for an encoder. No effect on a verdict.
14. **The eight numbers take more values than the ADR's words suggest.** B can move two cells, or along both axes, in one step (pushed, then its own move), and B's health can fall by 2. Health is counted in points, not as 0 to 1. Neither changes an R2 or a kind.
15. **A NaN in e is not caught.** Nothing bounds z in R1 to R3. With a NaN the fit would stop with an error, or the comparisons would read as a fail. It did not happen here.

## What I could not do

- **R4's second seed (927) was not run.** The time was used up. Seed 926 fails and both seeds must pass, so 927 cannot change R4's verdict.
- **R0 was not kept,** so my own measures (the table of cells, the fit in 64-bit numbers) do not cover it.
- **I did not test my guess about the reason,** and I ran no recipe outside the ADR's list.
- **I did not check the ADR's claims about the paper,** nor any number in the ADR's context other than R0's layout share of z.
- I read nothing outside the trial folder, and wrote only this file outside it.

Claude Fable 5.2, as independent reader, 2027-01-01.
