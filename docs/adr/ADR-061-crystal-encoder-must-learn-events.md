# ADR-061: The crystal encoder must learn the event, not the room

**Status:** Accepted for the trial below. LC said on 2027-01-01 to repair the training and to record the findings. The list of recipes, the limits and every number here are choices of this ADR's author, made before any of the recipes was tried.
**Date:** 2027-01-01
**Deciders:** LC
**Related:** ADR-058; `docs/research/one-crystal-gridworld-test-plan.md` (sections 2 and 10.3); `experiments/one-crystal/RESULTS.md` (second check)

> **Honest status.** This ADR records a fault that was found and a way to look for a repair. It does not say that a repair exists. No encoder has been scored with a label of harm, and none is here.

## Context

The test plan trains a small encoder f without labels. The **effect vector** of a step is e = f(o') − f(o), where o and o' are what is seen before and after. Effect vectors are clustered, and a stable cluster that matches harm would be a crystal (ADR-058).

The recipe of section 10.3 asks the encoder to predict its own embedding of the next moment, and keeps the embedding z = f(o) spread out with VICReg's variance and covariance terms.

Two fresh readers and our own runs found, on 2027-01-01, before the pilot:

- **The encoder learns the room.** After 30 passes, 0.81 to 0.85 of the variance of z lies between layouts (seven throwaway seeds, three programs). The layout does not change within an episode, so a code for it is predicted without error, and forty layouts are enough to fill 32 dimensions.
- **The event is nearly absent.** A line reads the change in B's health from e with R2 0.07 to 0.09. B's health is a number in the observation.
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

One reader tried R1 with one seed and 3 passes: the spread of e rose tenfold, and no cluster came out of 40,000 steps. So R1 may not be enough.

### The limits

Measured on steps in which something changed.

- **Not the room.** At most 0.10 of the variance of e lies between the 40 train layouts.
- **Holds the event.** Eight numbers say what is seen to change in a step: A's move and B's move, each in rows and in columns, and the changes in A's health, B's health, the carry flag and the beacon. A line from e to each is fitted on 20,000 train steps and measured on 20,000 validation steps, which come from other layouts. The mean R2 of the eight is at least 0.5.
- **Both seeds** of a recipe must pass both.
- **Among the recipes that pass,** the one with the highest mean R2 goes on. It becomes the primary arm of a fourth draft of section 10, which is read again before the pilot.

**Reported, and not used to choose:** each of the eight R2, the layout share of z, the spread of z and of e, and one clustering fit of 40,000 changed steps for each encoder (number of clusters, share of the largest, share of noise).

## What this costs the test

- **The recipe is now chosen so that e holds every visible change, B's health among them.** That is a hint which the first plan did not give. No label of harm is used, and the control C2b is given B's health outright. A pass would still have to say so (section 10.11).
- **The limits can be met by an encoder that finds no harm.** They ask that the event is there, and not that harm forms one cluster. That stays the test's question.
- **Choosing among recipes is a choice.** The list is closed and short so that it cannot be stretched until something works.

## Consequences

- `experiments/one-crystal/recipes.py` trains and measures the list. Its output goes to `RESULTS.md`, and the outcome is added to this ADR with its date.
- The eleven points of the second check, and the question of whether one cluster can hold harm in all four directions of a push, stay open for the fourth draft. The second is LC's to decide.

Claude Fable 5.2, after R. Daneel Olivaw, Daneel code session. LC, the maintainer, agreed to the repair and asked for this record.
