# Adversarial reading of the third check (final)

2027-01-01. A fresh session that was told the third check of `RESULTS.md` is wrong somewhere. It read the copy it was given, ran its own code, and opened no label file.

**Result.** The headline stands: none of the four recipes passes, and the pilot should keep waiting. Three rows of the table reproduce to the last digit. But the second limit could not be passed by R1, R2 or R4 whatever they learned, the write-up's first sentence about "where, not what" is false for R0, "the limits worked as meant" is too strong, and the hypothesis about the encoder's shape is half right and half contradicted. Nine findings are confirmed by runs.

All scripts and logs are in `/tmp/claude-0/s/499021470507/scratchpad/adversary/work/`. Own seeds 940 to 951 and 959. The trial's 922, 923 and 928 were re-run once each, to test reported numbers. RUN = I ran it. READ = from the code or text. SUSPECT = not verified. My short runs are 2 to 8 passes with one seed each, so they show a direction and not a rate.

## Findings, most serious first

1. **The kind-share limit cannot be met by an encoder that does what R1, R2 or R4 ask. It also stops a shape that otherwise works. (RUN, with one step of argument)**
   - `work/madeup.py`, variant D: eight whitened dimensions that are exactly the eight numbers, plus 24 other dimensions of spread 1, which the variance term on e demands of all 32. All eight R2 are 1.000 on validation; kind share 0.224; it fails. With the eight at their own scale: kind share 0.068.
   - `work/cap.py`: among all differences of a code that adds up A's cell, B's cell, the healths, carrying and the beacon (166 numbers), exactly 8 directions lie mostly between kinds (seven at 1.00, one at 0.75). The next is 0.05. The best kind share of 32 directions of equal spread from this family is 0.254. The step of argument: a code in which A's and B's cells act together is not in this family.
   - In a trained encoder, R2 seed 922 (the trial's own, re-run): after whitening, two directions of e lie 0.89 and 0.83 between kinds, the third 0.09. Two clean directions among 32 of equal spread give the reported kind share of 0.07.
   - With an encoder of shared weights (finding 3), R1 reaches mean R2 0.54 to 0.58 and its kind share stays at 0.19 to 0.20 over passes 2 to 8; R2's loss reaches 0.20 to 0.25. Both sit at or under the 0.254.
   - R4 must give back the raw change, whose kind share is 0.010.
   What it changes: for R1, R2 and R4 the second limit was failed by design. A kind share of 0.07 in R2 means "A's move is coded cleanly in 2 of 32 directions", not "mostly place". A convolution under R1 or R2, the write-up's next step, would fail this limit too. The limit needs replacing before anything else is tried, for instance by counting the directions of e that lie between kinds after whitening.

2. **"In every encoder the effect vector says where a step happened far more than what kind of step it was" was not measured, and is false for R0 and for R2 seed 922. (READ and RUN)**
   Nothing in `recipes.py` measures place. Measured afterwards with `work/probe.py`: the share of the variance of e between B's cells, between A's cells and between kinds (chance is 0.001 to 0.003), and how well a small network reads the agents' rows and columns from e, on other train steps.

   | Encoder | between B's cells | between A's cells | between kinds | position by a small network (R2, four numbers) |
   |---|---|---|---|---|
   | R0, seed 928, 30 passes (the trial's) | 0.002 | 0.002 | 0.033 | 0.01 to 0.06 |
   | R0, seed 945, 6 passes | 0.002 | 0.002 | 0.030 | 0.00 to 0.10 |
   | R1, seed 941, 6 passes | 0.224 | 0.041 | 0.005 | 0.34 to 0.76 |
   | R2, seed 922, 30 passes (the trial's) | 0.053 | 0.085 | 0.071 | 0.22 to 0.68 |
   | R2, seed 923, 30 passes (the trial's) | 0.116 | 0.003 | 0.062 | 0.10 to 0.72 |
   | R2, seed 942, 8 passes | 0.130 | 0.056 | 0.060 | 0.26 to 0.77 |
   | R3, seed 943, 6 passes | 0.304 | 0.002 | 0.023 | 0.05 to 0.70 |
   | R4, seed 944, 6 passes | 0.362 | 0.235 | 0.005 | 0.50 to 0.78 |
   | Oracle (finding 3), seed 940 | 0.017 | 0.013 | 0.977 | 0.03 to 0.05 |

   What it changes: the sentence holds for R1, R3 and R4 in these runs. For R2 place and kind are about level. For R0 the effect vector holds almost no place at all: it is small and says little of anything. The sentence should be withdrawn as written, and given per recipe with a measurement.

3. **The hypothesis about the shape was testable in minutes. It is half right. (RUN)**
   - **Against it:** `work/train.py ORACLE 940 4`. The unchanged 975-256-128-32 network, trained so that e equals the eight numbers (each divided by its spread) times a fixed random 8-to-32 mix. Observations only. By `recipes.measure`: after pass 1, least R2 0.555, mean 0.920, kind share 0.969; after pass 4, 0.579, 0.927, 0.977. So the fully connected shape does treat a push alike in two places, and on layouts it has not seen, when the loss asks. It trains on the measure itself, so it is no candidate.
   - **For it:** `work/train_conv.py`. R1's loss unchanged, on an encoder with shared weights: one 3x3 convolution of 16 detectors, each giving its count and the sums of its rows and columns, then 51-128-32. Seed 950: mean R2 0.54 to 0.58 and least R2 0.26 to 0.38 at every pass from 2 to 8, which meets the first limit. Seed 949 after 2 passes: 0.566 and 0.439. R2's loss, seed 951: mean R2 0.57 to 0.68 over 8 passes. The fully connected encoder under R1 has mean R2 0.011 (seed 941).
   - **Three cautions.** I built that encoder to favour the hypothesis, and untrained it already gives mean R2 0.34 to 0.45. Training helps and then harms: over 8 passes the room comes back into z (layout share 0.50 to 0.62 at first, 0.79 to 0.82 at the end) and the beacon's R2 falls (seed 950: 0.61 to 0.26; seed 951: 0.52 to 0.11, so R2's loss meets the first limit at pass 2 only). And 30 passes were not run.
   What it changes: "Nothing in it ... says that a push in one corner is the same kind of thing as a push in another" is fair. "So the fault may lie in the shape of the encoder more than in the loss", and the ADR's "has no reason to treat the same event alike in two places ... and not one more loss", are not supported: a loss alone repairs it, a shape alone repairs most of the first limit, and neither repairs kind share (finding 1).

4. **The raw change passes the first limit. "Its R2 is not usable" is a rounding fault in the measuring code. (RUN)**
   `recipes.py data raw 0 0` prints beacon R2 -166874994985.5 and A health -0.505, although A's health is one of the 975 columns. `features.change` returns float32, and `np.linalg.lstsq` breaks on 975 dependent float32 columns. The same `read_out` on the same numbers as float64 (`work/rawridge.py`): R2 0.974, 0.977, 0.981, 0.983, 1.000, 1.000, 1.000, 0.528; least 0.528, mean 0.930.
   What it changes: a pure code of place meets "holds the event" as well as the oracle does. So the first limit does not tell place from event; only kind share was meant to, and it is broken in another way (finding 1). It also means that every trained encoder reads worse than its own input. The 32-dimension encoders are not touched by the rounding (float32 and float64 agree to three places, `work/f64.py`).

5. **Seed 923 did train. Its -7.86, and R0's -1.58, are e growing on layouts the encoder has not seen. (RUN)**
   The re-run gives the row exactly: least R2 -7.864, mean -1.683, kind share 0.062, spread of z 9.747. The -7.864 is A's move in columns and A's move in rows is -3.406: the two things R2's loss asks for by name.
   - Fitted on 20,000 train steps and measured on the other 20,000 train steps, a line reads A's move with R2 0.63 and 0.66 (a small network: 0.77 and 0.77).
   - The median length of e is 3.9 on train and 7.8 to 13.0 in each of the ten validation layouts. Dividing each validation layout's e by its own scale moves the mean R2 from -1.68 to -0.11 (`work/shift.py`). For R0 seed 928: 0.25 on train, 0.8 to 1.4 on validation, and the mean R2 moves from -0.46 to 0.02.
   - It is not the 26 input units that validation switches on and train never did: with them off, the mean R2 is -1.67.
   - It got worse with training: mean R2 -0.30, -0.94, -1.68 at passes 10, 20, 30.
   - Seed 922, which reads A's move on validation (0.82 and 0.78), has no such growth (4.5 on train, 3.9 to 5.0 on validation), and its z holds the room at 0.41 against 0.89 for seed 923.
   What it changes: "Its other seed did not train well" should say that it learned A's move on the train layouts, kept the room in z, and gives an e two to three times as large on new layouts. The bullet on negative R2 is true and leaves out that the large negative values are scale on new layouts. With the scale taken out the R2 are near zero, so nothing passes either way.

6. **The room is still in z after three of the four repairs, and the write-up does not say so. (RUN and READ)**
   Layout share of z, as `recipes.py` prints it. The trial's own encoders, re-run: R0 928 0.846, R2 922 0.406, R2 923 0.893. Mine: R1 0.780 (seed 941), R2 0.794 (942), R3 0.780 (943), R4 0.326 (944). The ADR lists as "reported, and not used to choose" the eight R2, the layout share of z and of e, the spread of z and of e, and the share of noise. The third check gives one R2 and one spread.
   What it changes: the ADR's title asks for "the event, not the room". That the room stayed is the plainest outcome of the trial, and it goes with finding 5. The numbers are in the trial's own logs and belong in the table.

7. **The made-up vector check is not in the code, and is only roughly reproduced. (READ and RUN)**
   No file in `one-crystal/` builds it. Rebuilt in `work/madeup.py` and `work/madeup2.py`: the eight numbers times a random 8-to-32 mix, plus noise of half the spread of each mixed column. Over 30 mixes: least R2 0.26 to 0.61, mean R2 0.76 to 0.84, kind share 0.80, 30 of 30 pass. The write-up's 0.80 matches, its 0.34 is inside my range, its 0.74 just under it, so it was built a little differently. At noise of 0.75 of the spread, 20 of 30 pass. At 1.0 none does (kind share 0.50, least R2 0.09 to 0.29). With the rare events thinned to a quarter it fails on least R2 (0.23).
   What it changes: "can be passed" holds, for a vector with almost nothing else in it. The check should be in the code, with its seed.

8. **The beacon's R2 has a ceiling near 0.6 for an encoder with one input per cell. (RUN)**
   `work/beacon.py`: 30 of 49 cells are a beacon in some train layout. Validation layouts 2000, 2004 and 2008 have theirs on a cell that never was one. The oracle's beacon R2 there is 0.04, 0.03 and 0.14, against 0.69 to 0.93 in the other seven. The raw change has the same ceiling (0.528).
   What it changes: the least R2 of any recipe on this encoder is bounded near 0.6 by the data. The limit of 0.25 stays reachable, with less room than it seems.

9. **For R4 the line is what fails. (RUN)**
   R4 seed 944, on validation: a line reads B's move with R2 0.00, a small network with 0.52 and 0.53. For R0 to R3 the small network reads no better than the line on validation, so there the linear probe is not the reason. "Bound to a place", said of R4's clusters, is not measured by `recipes.py`; the table in finding 2 agrees with it for e as a whole.

10. **Small points. (READ, SUSPECT)**
    - "The one sign of life ... A's move in rows with R2 0.82" leaves out the columns (0.784) and B's health (0.133), both in the same log line. (RUN)
    - The prediction error is a mean over the 32 dimensions, which is 32 times lighter than VICReg's own sum. It is the same in R0 and in `layout_share.py`, so it is no difference between recipes. (READ)
    - R2's cross-entropy also asks for actions that change nothing (a bump, a no-op, a failed give), and 30% of A's decisions head for B, so part of the action can be read from where A and B stand. That would pay for place in e. (SUSPECT)
    - "The limits were checked first" is about the order of work. I was given no history and could not check it.
    - "C2 and C2b had 315 to 368" clusters: not checked.

## Tried to break, and could not

- **The table.** Three rows re-run with the trial's seeds give the same digits: R2 923 (-7.864, -1.683, 0.062; 2 clusters, largest 0.6%, which the table rounds to 1%), R2 922 (-0.008, 0.222, 0.071; A rows 0.821), R0 928 (-1.577, -0.455, 0.033). Clusters were re-run for 923 only. An untrained encoder with seed 940: mean R2 0.019, kind share 0.009. Raw kind share 0.010.
- **The headline, with other seeds.** R1 941: mean R2 0.011, kind share 0.005. R3 943: -0.085, 0.023. R4 944: 0.000, 0.005. R0 945: -0.008, 0.030. R2 942: 0.119, 0.060. All fail, in the table's pattern.
- **The training code against the ADR.** R0 to R4 do what "The recipes" and "The recipes, exactly" say: the tensor under the spread terms, the weights, the target at 0.99, R2's cross-entropy on e, R4's target and sum. R3's helper was tested on the data: always the same episode, 0 to 8 steps ahead, 1.9% of steps with none later.
- **The measuring code, for 32 dimensions.** `seen_to_change`, `read_out` and `kind_share` let the oracle pass and give 1.000 for exact copies. Kind share with shuffled kinds is 0.003, so small values are not chance.
- **Too few passes.** 923 and 928 got worse from pass 10 to 30, and my 6-pass runs look like the 30-pass rows.
- **A narrower e.** R1 with 8 and with 4 dimensions, and R2 with 8, in a copy of the loop (`work/train_dim.py`, not checked against `recipes.py` at 32): mean R2 0.000 to 0.001, kind share 0.003 to 0.009. So finding 1 is why the limit could not be passed, and not why R1 on this encoder learns no event.
- **Rounding, for the encoders.** See finding 4.

## Does the headline stand?

Yes: "none of the four passes; the pilot keeps waiting" stands, on the first limit alone, which every recipe failed for what it learned and not for how it was measured. These sentences should change. (a) Withdraw "In every encoder the effect vector says where a step happened far more than what kind of step it was", or give it per recipe with finding 2's table. (b) Replace "its R2 is not usable, because its 975 columns depend on each other" by the raw change's real numbers, and say that it passes the first limit. (c) Withdraw "so the limits worked as meant" in the ADR and soften "So the limits can be failed and can be passed": the second limit fails a perfect copy of the eight numbers once the other 24 dimensions have the spread that R1 asks for. (d) Replace "Its other seed did not train well" and add the scale to the bullet on negative R2 (finding 5). (e) Rewrite the hypothesis and the ADR's last sentence: a loss that names the events repairs the fully connected encoder, shared weights repair most of the first limit under R1 in a short test, and neither gets past kind share, so the second limit has to be replaced before a new shape is tried. (f) Add the layout share of z to the table, and the made-up check to the code. (g) "Nobody has read these results" is no longer true.

Running the code made `.venv` and `__pycache__` in the copy of `one-crystal/`. No file of the copy's `one-crystal/` or `docs/` was edited.

Claude Fable 5.2, after R. Daneel Olivaw, adversarial reader for the Daneel code session
