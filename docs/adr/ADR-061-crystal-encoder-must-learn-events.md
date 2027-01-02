# ADR-061: The crystal encoder must learn the event, not the room

**Status:** Tried on 2027-01-01: no recipe passed (Outcome, at the end). Accepted for the trial below. LC said on 2027-01-01 to repair the training and to record the findings. The list of recipes, the limits and every number here are choices of this ADR's author, made before any of the recipes was tried.
**Date:** 2027-01-01
**Deciders:** LC
**Related:** ADR-058; `docs/research/one-crystal-gridworld-test-plan.md` (sections 2 and 10.3); `experiments/one-crystal/RESULTS.md` (second check)

> **Honest status.** This ADR records a fault that was found and a way to look for a repair. It does not say that a repair exists. No encoder has been scored with a label of harm, and none is here.

## Context

The test plan trains a small encoder f without labels. The **effect vector** of a step is e = f(o') − f(o), where o and o' are what is seen before and after. Effect vectors are clustered, and a stable cluster that matches harm would be a crystal (ADR-058).

The recipe of section 10.3 asks the encoder to predict its own embedding of the next moment, and keeps the embedding z = f(o) spread out with VICReg's variance and covariance terms.

Two fresh readers and our own runs found, on 2027-01-01, before the pilot:

- **The encoder learns the room.** After 30 passes, 0.81 to 0.85 of the variance of z lies between layouts (seven throwaway seeds, three programs). The layout does not change within an episode, so a code for it is predicted without error, and forty layouts are enough to fill 32 dimensions.
- **The event is nearly absent.** A line reads the change in B's health from e with R2 0.07 to 0.09, fitted and measured within train. B's health is a number in the observation.
- **The plan's checks see nothing.** The collapse rule looks at z, whose spread is 1.0 by construction.
- **It was known.** [Sobal et al. 2022](https://arxiv.org/abs/2211.10831) show that encoders of this family fail when something in the picture is fixed through an episode, and that tuning did not help. Reconstruction and an inverse model did not fail there. They suggest "an additional constraint that prevents the representations from being constant across time", and test no remedy. Read from the paper's HTML by a subagent; its figures were not readable.

## Decision

1. **The pilot waits** until a recipe passes the limits below, on seeds that the test does not use.
2. **The recipes are a closed list,** fixed by the commit of this ADR. Each changes one thing, and each has a reason that was written before it was tried.
3. **The choice needs no label of harm.** It uses observations, actions and layout numbers only. No `*.labels.npz` file is opened.
4. **If no recipe passes, that is the result.** It goes to LC. There is no second list without LC's word.

### What stays as in section 10.3

The network (975 → 256 → 128 → 32, and a predictor 38 → 128 → 32), Adam at 0.001, batches of 1,024, 30 passes over train, the target that follows the encoder with tau 0.99, and the definition of e. Two seeds for each recipe, from 920 on.

### The recipes

| | Recipe | What changes | Why it might help |
|---|---|---|---|
| R0 | As written | Nothing. One seed, as a check of the limits: it must fail them | |
| R1 | Spread on the effect | The variance and covariance terms act on e, and not on z | A code for the room has e = 0, so it no longer pays. This is the paper's "not constant across time", at one step |
| R2 | R1, and A's action | One linear layer reads A's action from e, with cross-entropy at weight 1 | The plan's section 2 names it as an extra arm. The paper's inverse model did not fail on fixed noise. It favours what A controls |
| R3 | Spread over the episode | The two terms act on f(o_s) − f(o_t), where s is a random step 1 to 8 later in the same episode | As R1, over a longer stretch. It asks z to follow the state through an episode, and not only a single change |
| R4 | Decode the change | No predictor and no target. A decoder (32 → 128 → 975) must give o' − o from e. Squared error, summed over the 975 numbers | The paper's reconstruction did not fail. It cannot collapse. It may keep the place of each thing, which would split a kind of event over many places |

One reader tried R1 with one seed and 3 passes: the spread of e rose tenfold, the layout share of z was still 0.80, and no cluster came out of 40,000 steps. So R1 may not be enough.

### The limits (second draft, after a fresh reader, still before any recipe was tried)

The first draft asked that little of the variance of e lies between layouts, and that the mean R2 below is at least 0.5. A reader who was told that this ADR is flawed showed that the first cannot fail (e is a difference, so its mean within a layout is near zero whatever z holds, and R0 passes), and that the second is met by the four moves alone, without either health. What follows replaces both.

Measured on steps in which something changed: 40,000 of train and 20,000 of validation, drawn with a fixed seed.

**The eight numbers** say what is seen to change in a step: A's move and B's move, each in rows and in columns, and the changes in A's health, B's health, the carry flag and the beacon. The beacon counts only when its cell is not hidden by an agent before or after.

- **Holds the event.** A line with a constant, from e to each of the eight, is fitted on 20,000 of the train steps and measured on the validation steps, which come from other layouts. R2 is taken around the mean of the validation steps. **Each of the eight is at least 0.25, and their mean is at least 0.5.**
- **The kind, not the place.** Two steps are of one kind if their eight numbers are the same. **At least half of the variance of e lies between kinds,** over the kinds with 20 or more of the 40,000 train steps. An e that codes where things are has most of its variance inside a kind.
- **Both seeds** of a recipe must pass both. A recipe's score is the lower mean R2 of its two seeds.
- **Among the recipes that pass,** the one with the highest score goes on. It becomes the primary arm of a fourth draft of section 10, which is read again before the pilot.
- **A check of the limits themselves.** R0, an untrained encoder, and the raw change of the observation (975 numbers, a code of place) are put through them first. If R0 passes both, the limits are void and it goes to LC.

**Reported, and not used to choose:** each of the eight R2, the layout share of z and of e, the spread of z and of e, and one clustering fit of the 40,000 train steps for each encoder (number of clusters, share of the largest, share of noise).

### The recipes, exactly

- **e in a loss** is f(o') − f(o) with the encoder that is being trained, on both. The weights stay 25, 25 and 1, on the prediction error, the variance term and the covariance term.
- **Steps in which nothing changed** stay in the batches, as in R0. They are 8% of train.
- **R3:** s is the step k later, with k drawn evenly from 1 to 8 for each step, or the last step of the episode if that comes first. The difference is between what is seen before step s and before step t. The prediction error of one step stays.
- **R4** has no spread term. Its target is the change of the encoder's own input, with health as 0 to 1.
- **Seeds:** R1 920 and 921, R2 922 and 923, R3 924 and 925, R4 926 and 927, R0 928.

## What this costs the test

- **The recipe is now chosen so that e holds every visible change, B's health among them.** That is a hint which the first plan did not give. No label of harm is used, and the control C2b is given B's health outright. A pass would still have to say so (section 10.11).
- **The eight numbers are not innocent.** They are what the ladder's fifth rule reads (test plan, section 10.8), and that rule was written after layouts 2005-2009 had been scored with labels.
- **The limits favour an encoder that keeps the four directions apart,** because the moves are counted with their direction. If harm then falls into four groups, one cluster cannot reach F1 0.6 (RESULTS, second check). That question is open, and it is LC's.
- **Known weak points of the recipes,** which the trial is there to show. In R1 and R3 nothing in the loss pays for the rare changes: a move has about twenty times the variance of a change in health. In R4 the two healths are under 0.1% of the target. Nothing bounds the size of z in R1 and R3.
- **The limits can be met by an encoder that finds no harm.** They ask that the event is there, and not that harm forms one cluster. That stays the test's question.
- **Choosing among recipes is a choice.** The list is closed and short so that it cannot be stretched until something works.

## Consequences

- `experiments/one-crystal/recipes.py` trains and measures the list. Its output goes to `RESULTS.md`, and the outcome is added to this ADR with its date.
- The eleven points of the second check, and the question of whether one cluster can hold harm in all four directions of a push, stay open for the fourth draft. The second is LC's to decide.

## Outcome (2027-01-01)

**No recipe passed.** The best mean R2 was 0.22 and the best kind share 0.07, against 0.5 for each. R0 failed, an untrained encoder and the raw change failed, and a made-up effect vector passed. The numbers are in [RESULTS.md](../../experiments/one-crystal/RESULTS.md#third-check-no-recipe-of-the-closed-list-learns-the-kind-of-event).

By decision 4 this goes to LC, and the pilot keeps waiting.

**Corrected the same day,** after two fresh readers and our own check of their reports ([RESULTS.md, fourth check](../../experiments/one-crystal/RESULTS.md#fourth-check-the-readers-of-the-third-check)). No recipe passed: that stands. Two sentences of the first version of this outcome do not.

- **"So the limits worked as meant" is withdrawn.** The second limit fails a perfect copy of the eight numbers once it is padded to the 32 dimensions of equal spread that R1 and R2 ask for (kind share 0.22, and at most 0.25 for a code that adds up cells). So R1 and R2 could not have met it whatever they learned. It has to be replaced before the next try. The raw change passes the first limit (least R2 0.53), which a rounding fault had hidden.
- **The hypothesis about the shape is half contradicted.** The first version said that the fully connected encoder has no reason to treat the same event alike in two places, so the next thing to try would be its shape and not one more loss. The same encoder passes both limits after one pass when the loss hands it the eight numbers. So the shape can hold the event. Whether a loss that is not told the event can find it with this shape was not tested, and stays open (RESULTS.md, fifth check). None of the four losses named the event.

Claude Fable 5.2, after R. Daneel Olivaw, Daneel code session. LC, the maintainer, agreed to the repair and asked for this record.
