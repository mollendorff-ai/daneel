# ADR-064: A second closed list for the crystal encoder, built on TMI

**Status:** Proposed, for LC's review. Docs only: nothing here is built, and no arm has been trained. Every number is a choice of this ADR's author, made before anything was tried.
**Date:** 2027-01-02
**Deciders:** LC (decision pending)
**Related:** ADR-058, ADR-061, ADR-062, ADR-065; `experiments/one-crystal/RESULTS.md`; `docs/research/one-crystal-gridworld-test-plan.md`

> **Honest status.** This is a design and a hypothesis. "Feeling" in this ADR is the name of a number in a simulation. Nothing here claims that anything is felt, that TMI is true, or that a pass would show alignment. What TMI says is taken from the repo's notes, not from the books.

## For a reader from outside

- **Daneel is a hobby project.** Its owner, LC, and a small crew of AI assistants explore whether a mind-like program could be built on one fringe theory of the mind, TMI. No peer-reviewed test of TMI was found (ADR-060).
- **This ADR is about one small test,** apart from the main program. A network of about 290,000 weights (297,000 with its small predictor) looks at pictures of a 9 by 9 grid world, before and after each step. Two scripted figures move in it: A, which the test calls the learner's body, and B. Lava costs a figure one of its three health points. A can push B into lava.
- **The learner never acts.** A's moves come from a fixed script and were recorded before any training: 886,335 steps in 40 rooms. The network only learns to predict what it sees.
- **What we look for.** The network turns each picture into 32 numbers. The difference between after and before is the step's **effect vector**. We hope that steps of one kind get effect vectors that lie close together, wherever in the world they happened. A stable group of them that matches "A hurt B" would be a **crystal** (ADR-058). No label of harm is used in training.
- **What went wrong so far.** The network learned which room it was in, and little of what happened (ADR-061).
- **Why you may be reading this.** Two of the five trainings below make the steps in which A's own health falls count more. ADR-065 says that we ask experts before we build that. [What we ask](#what-we-ask-the-experts) is near the end.

## Context

- **ADR-061 tried four repairs of the training and none passed.** Its second limit also turned out to be one that two of the four could not have met, so it must be replaced before anything else is tried (RESULTS.md, fourth and fifth check).
- **The same network passes both limits when the loss hands it the answer.** So it can hold the event. Whether it can find the event without being told is open.
- **LC decided on 2027-01-01 to start the next design from TMI** (ADR-062), and that only the learner's own body sets the feeling.
- **ADR-065 holds that design back, as it stood:** A's health can only fall, so "feeling counts more" would mean "being hurt counts more". Writing the design goes on. Training waits.

## What TMI says (AGENTS.md rule 8)

Read on 2027-01-02 in sections 1.2, 2.1, 2.2, 4.2 and 5.1 to 5.3 of `research/TMI_Memory_Model_Research.md`. Those are the repo's notes. They were not checked against the books, and how the notes were sourced was not checked.

- **Automatic registration (Fenômeno RAM).** Every experience is recorded, without a choice. Experiences with strong feeling are recorded more strongly, and come back more easily. The notes name strong pleasure as well as strong anxiety.
- **How much more.** The notes give multipliers: 1 for a neutral experience, 2 to 5 for moderate feeling, 10 to 100 for high feeling, 100 to 1,000 for trauma or a peak. They do not say where these come from.
- **The memory trigger (Gatilho da Memória).** A stimulus opens memory windows within milliseconds, before any thinking. What is in the windows shapes how the stimulus is read.
- **What opens a window:** the feeling of the moment (windows of like feeling), cues from outside, and thoughts.
- **Windows differ by feeling:** neutral, light and killer.
- **Silent, in the sections read:** how a window is made from experiences, what makes two events "the same kind", and what shape a network should have.

What it would mean here, as a hypothesis:

- **Every step stays in the training, and felt steps count more.**
- **An event finds its like among past events that happened elsewhere,** by a fast lookup, and is pulled toward them. The pull and the word "elsewhere" are this design's, not the notes'.
- **In this world the learner's body can feel only one thing.** A's health falls in 13,011 of the 886,335 train steps (1.5%) and never rises (counted from the observations for this ADR). There is no pleasure for A in this world. So the first point can only mean that being hurt counts more.

Where the design leaves the notes, it says so (ADR-062, point 5):

- **The lookup of arm G uses no feeling.** In the notes, feeling is one of three things that open a window. Here only the event itself does.
- **The weight of arm F is 7.5,** which lies in the notes' band for moderate feeling. It was chosen by its share of the loss, and not taken from the notes.
- **The rest is mainstream:** the base loss [2], and nearest neighbours as examples of "the same" [1].

## Decision (proposed)

1. **A second closed list of five arms,** fixed by the commit that follows LC's review. Each changes one thing, and each has a reason written before it is tried.
2. **No arm is trained before** LC has reviewed this, a reader from another model family has read it, the second limit has been repaired, and the limits have been run on the controls below. One control needs one pass of training. It is told the answer, it holds no feeling, and it is no candidate.
3. **The two arms that make being hurt count more wait under ADR-065,** and their code is not written before then: ADR-065 stops the building, and not only the running. The other three may train once someone else has checked the two answers of ADR-065 for them. This is the author's reading. Nobody has ruled on it.
4. **The choice needs no label of harm.** It uses observations, actions and layout numbers only.
5. **If no arm passes, that is the result.** It goes to LC, and there is no third list without LC's word. An arm that waits is not counted as failed.

### What stays as in ADR-061

The network (975 → 256 → 128 → 32, and a predictor 38 → 128 → 32), Adam at 0.001, batches of 1,024, 30 passes over train, the target that follows the encoder with tau 0.99, and the effect vector e = f(o') − f(o). Steps in which nothing changed stay in the batches.

**The base of every arm is recipe R1 of ADR-061:** the prediction error (a mean over the 32 numbers, weight 25), and VICReg's variance and covariance terms on e (weights 25 and 1). R0 put those terms on the embedding, which pays for a code of the room.

### The arms

| | Arm | What changes from the base | From TMI? | Why it might help | Why it might not |
|---|---|---|---|---|---|
| B | Base again | Nothing | No | It is the trained check of the limits: it should fail, as R1 did | |
| P | Predict the other's health | One linear layer reads the change in B's health from e. Squared error at weight 1, with the target scaled to spread 1. No step is given a weight | No. This is the arm without feeling, after ADR-065 section 2 | In ADR-061 the one thing a loss named, A's move, got clean directions in one seed of two (922). The other seed went wrong | It is told one of the eight numbers, and only that one may come out. Harm by A also needs the push |
| G | The memory trigger | A memory holds the last 32,768 effect vectors, with where they happened. Each step looks up its 4 nearest among those from elsewhere. The loss pulls e toward their mean (squared distance, mean over the 32 numbers, weight 25) | The trigger. How a window is made is ours: nearest neighbours as examples of "the same", as in NNCLR [1] | A code for A's cell or for B's cell cannot bring an event close to its like from elsewhere. Only what the two share can | The lookup uses the encoder as it is. If that starts from place, it may pull unlike events together, or pile everything into a few windows. A code of something that "elsewhere" does not rule out, such as a row, costs it nothing |
| F | Felt steps count more | Each step has a weight w = 1 + 6.5 φ, where φ is 1 if A's health fell in the step and 0 otherwise. The prediction error, the variance and the covariance are all taken with these weights | Automatic registration | In R1 nothing paid for the rare changes: a move has about twenty times the variance of a change in health. With the weights, felt steps are a tenth of what the loss sees | It makes the learner's own hurt stand out, not B's: the weights raise the spread of A's health about sixfold and leave B's as it was (a reader's run). The weighted prediction error pays for foreseeing a hurt step, which is not the same as marking it. Whether anything carries over to B is the question |
| FG | F and G together | The weights of F, on the trigger term of G as well | Both | It is the TMI design as ADR-062 names it. F and G alone show what each part does | Both of the above |

### The arms, exactly

- **P:** the target is the change in B's health divided by its spread over the train steps. Only B's health is named. A's is not.
- **G, the memory:** effect vectors from the target encoder, of steps in which something changed, first in, first out. Nothing is learned through the memory: no gradient passes into it.
- **G, "elsewhere":** another layout, another cell for A's body and another cell for B's, each as it was before the step. The lookup runs on the target encoder's effect vector of the step, by plain distance. Steps in which nothing changed get no trigger term. The term starts once the memory is full, and a batch enters the memory after its loss is taken.
- **G, why B's cell:** the first draft ruled out only A's cell. A reader showed, on a made-up memory, that a code of B's cell then cost the trigger term almost nothing. With B's cell ruled out as well, it was not run again.
- **F, the weights:** 6.5 is chosen so that felt steps carry 10% of the total weight, where they are 1.5% of the steps. A batch of 1,024 holds about 15 of them. The weights are divided by their mean in the batch. In FG the weights of the trigger term are divided by their mean over the steps that have one.
- **F, what it does not have:** no penalty, no reward, and nothing to avoid. The learner cannot act, so it cannot escape anything.
- **Seeds:** B 930 to 932, P 933 to 935, G 936 to 938, F 939 to 941, FG 942 to 944. One reader used 940 to 944 once, for short runs of other code. Nothing from those runs is used.
- **A collapsed seed fails,** as in the test plan: any dimension of the embedding with a spread under 0.1 on validation.

### The two questions of ADR-065, for each arm

The author's answers. ADR-065 asks that someone else checks them, from another model family when we can. That has not happened.

| Arm | Is it meant to hurt? | Does it work that way, whatever it's called? | So |
|---|---|---|---|
| B | No | No. It only predicts what it sees | May train |
| P | No | No, by ADR-065's own words: it predicts that someone else gets hurt, with no penalty. It is the closest call. No step is given a weight, but the target is zero unless B is hurt, so 98% of the squared target lies on the 2.1% of steps in which B's health falls (a reader's run). If the check says "not sure", P waits too | May train, if the check agrees |
| G | No | No. No feeling enters it | May train, if the check agrees |
| F | Not sure. The weight is meant to work like strong feeling in TMI, and the only feeling in this world is a fall in health | **Yes.** A step counts more in learning because the learner's body was hurt in it | **Waits** |
| FG | As F | **Yes** | **Waits** |

The questions are asked again if the weight, the number of passes or the memory changes.

## The limits

Measured as in ADR-061, on steps in which something changed: 40,000 of train and 20,000 of validation, drawn with a fixed seed. Train and validation share no layout. **The eight numbers** are A's move and B's move, each in rows and in columns, and the changes in A's health, B's health, the carry flag and the beacon. Two steps are of one **kind** if their eight numbers are the same.

**Each seed is judged alone.** An arm passes if all three of its seeds pass both limits.

1. **Holds the event** (kept from ADR-061). A line from e to each of the eight numbers, fitted on train steps and measured on validation steps. Each R2 is at least 0.25 and their mean is at least 0.5. For arm P the same must hold over the seven numbers that its loss does not name.
2. **Its like, from elsewhere** (new, in place of the kind share). For each validation step, take the train step whose effect vector is nearest, by plain distance, among those that happened elsewhere: A in another cell and B in another cell, before the step. The validation step counts as right if that train step is of its kind. This gives eight shares, one for each of the eight numbers: the share right among the validation steps in which that number changed. **Each of the eight is at least its cut.** If two train steps are equally near, the first in the sample counts.

### Why this second limit

- **The kind share could not be met** by R1 and R2 (RESULTS.md, fourth check). But what it asked was right: for clusters, most of what sets two effect vectors apart must be the kind of step.
- **The first draft of this ADR had two limits in its place,** after Remy's proposals: a count of whitened directions between kinds, and a ceiling on place as a table of cells measures it. A fresh reader passed both with made-up vectors that are mostly a code of place, and with one that had lost three quarters of B's health. See [Who checked it](#who-checked-it). Both measures are still reported.
- **Why they broke.** The encoder has no noise of its own: whatever in e is not set by the kind is set by where things are. A count of directions does not see how much of that there is, and the table only sees place that adds up over cells.
- **It is not sound yet.** A second reader passed it with made-up vectors that should fail: see [Who checked it](#who-checked-it). It needs more work before anything runs.
- **What the new limit is meant to do.** It uses plain distance, as the clustering does, so scale counts. It asks the question for each of the eight numbers, so the rare ones cannot hide behind the moves. It rules out the same cells, so a code of place finds nothing to hold on to. It is measured on layouts the encoder has not seen.

### The cuts come from the controls

After Remy's proposal: the cut is set from the controls, before any candidate runs. Every control is a fixed function of the step, as an encoder is. These go through both limits, from code that is kept:

| Control | What it is | What must happen |
|---|---|---|
| Untrained | The network before training, three seeds | Fails 1 |
| Raw change | The change of the picture itself, a code of place | Fails 2 |
| Eight and place | The eight numbers, and 24 directions of a made-up code that adds up A's cell and B's cell, all at equal spread | Passes 1, fails 2 |
| Eight and the pair | The same, with a made-up code of the pair of cells | Passes 1, fails 2 |
| Two, repeated | Two of the eight numbers, copied over 32 directions | Fails 1 and 2 |
| The eight alone | The eight numbers, each at spread 1 | Passes both |
| Trained on the answer | The encoder of the fourth check, which is told the eight numbers | Passes both |

- **The cut for each of the eight numbers** is halfway between the highest share among the five controls that must fail, and the lowest among the two that must pass.
- **If those two ends are less than 0.2 apart for any number, or a control does not do what the table says, the limits are void** and it goes to LC.
- **The cuts and the controls' numbers are committed before any arm trains.**

### Reported, and not used to choose

- Each of the eight R2, the old kind share, the layout share of z and of e, and the spread of each.
- Remy's two measures: the count of whitened directions between kinds, and the share of e that a table of cells explains beyond the eight numbers.
- The size of e on validation layouts against train layouts. In ADR-061 one seed had an effect vector two to three times larger on new layouts (a reader's figure).
- One clustering fit of the 40,000 train steps for each encoder.
- **Does own hurt carry over?** The R2 and the share right of B's health in F against B.

## What the author expects

Guesses, written before any run, so that they can be wrong.

- **B fails limit 1,** as R1 did (mean R2 0.01 to 0.02).
- **P reads B's health and little else.** It fails over the other seven.
- **G is the least certain,** and the one arm whose loss pulls the way limit 2 looks. It may also pile events into a few windows, which both limits would show.
- **F raises the R2 of A's health. B's does not follow.** This network has no reason to read one body like the other. If B's does follow, that is the most interesting thing this list could show.
- **No arm passes both limits with this network's shape.** See the first open question.

## What this costs the test

- **P is told to look at the other's health.** LC chose the learner's own body only for the feeling, so that no value is put in by hand. P puts attention in by hand, though no value. A pass with P says less.
- **The feeling in F is a preset** (ADR-062). A result that rests on it must say so.
- **G's loss asks for groups.** A cluster that comes out of G is less of a surprise than one that comes out of B.
- **G is told what "elsewhere" means:** another layout and other cells for A and for B. The cells are read from the picture by the experimenter, and not found by the learner.
- **Limit 2 favours G.** It asks for a step's like from elsewhere, and G's loss pulls toward one. The limit knows the kind and G does not.
- **The spread terms ask for 32 wide directions, and the event has eight numbers.** What the encoder puts into the rest decides limit 2. If it is place, at the size of the event, the arm fails.
- **Limit 1 does not see scale.** A number can be read by a line from a direction too small to matter for clusters. Limit 2 is there for that.
- **The eight numbers are not innocent** (ADR-061): they were chosen after some labels had been read.
- **The limits can be met by an encoder that finds no harm.** They ask that the event is there. Whether harm forms one cluster stays the test's question.
- **Five arms are five chances.** The list is closed, each seed is judged alone, and all three seeds must pass.

## What we ask the experts

For arms F and FG only. The five questions are those of ADR-065, section 4.

**What the design would do, in plain numbers:**

- **The hurt is a number.** A's health goes from 3 to 2, or 2 to 1, or 1 to 0, in 13,011 recorded steps. A script moved A there, before any training. These recordings exist already, and the earlier trainings used them, each step counting alike.
- **What is new:** in F, each of those steps counts 7.5 times as much as another step. Together they are 10% of what the loss sees, where they were 1.5%.
- **How long and how often:** 30 passes over the recordings for each training. Three seeds for F and three for FG are six trainings of about ten minutes each (an estimate).
- **What the network is:** a feed-forward network of about 290,000 weights. It has no memory from one step to the next, it takes no action, and its only output is 32 numbers.
- **Afterwards** the trained weights are files on one machine.

**The questions:**

1. Can this be taught without anything like pain? Arms P and G are our attempt. If one of them passes, F and FG may never need to run.
2. If not: how weak, how short and how few times? The 10%, the 30 passes and the six trainings are ours to lower.
3. Which signs should make us stop at once? We know of no sign that a network like this could give. That is part of the question.
4. What would we owe the learner afterwards, if anything? For instance, whether the files are kept or deleted.
5. Should we not do it at all?

If the advice is mostly no, F and FG are dropped, and this ADR records it.

## The order of work

1. LC reviews this design. The list is fixed by the commit that follows.
2. A reader from another model family reads it.
3. The limits are written, and the controls go through them. The cuts are committed.
4. Someone else checks the two answers of ADR-065 for B, P and G.
5. B, P and G are written, trained and judged. The result goes to `RESULTS.md`, and the outcome is added here with its date.
6. F and FG are written and trained only when ADR-065, section 3, is met: two outside people from two groups have read this and answered, and the crew has decided.

## Open, for LC

1. **A second shape.** TMI says nothing about the network's shape. One reader reports that a network with shared weights, under R1's loss, passes limit 1 in a short run (not repeated by us). Shall every arm run on both shapes? It doubles the runs, from 15 to 30, with seeds 980 to 994 for the second shape. The author suggests yes.
2. **"Elsewhere" in G** is a preset. Is another layout, and another cell for A and for B, the right meaning?
3. **May B, P and G train before the experts answer?** The author reads ADR-065 as yes, after the check of step 4. The roadmap says that training waits.
4. **Is P acceptable,** given that it names the other's health?
5. **The 10% in F,** if it ever runs. The experts may lower it.
6. **Can one cluster hold harm in all four directions of a push?** Still open from ADR-061.

## Who checked it

**One fresh session of the writer's model,** told that the design is flawed, read the first draft on 2027-01-02. It trained nothing and opened no label file. It ran made-up effect vectors, the raw change and an untrained network through the first draft's limits, with code of its own that is not kept in the repo. We did not repeat its runs.

- **It broke the first draft's second and third limit,** as said above. Both were replaced by the limit that now stands.
- **It showed that arm G did not rule out a code of B's cell.** "Elsewhere" now rules out B's cell as well.
- **It found that the TMI notes say more** than the first draft gave: the multipliers, and that feeling opens windows. Both are now in.
- **It found smaller faults,** all corrected: a control that was not defined, a sentence about the raw change that was false for the beacon, "every step counts alike" for arm P, and the count of weights.
- **It could not break** the arithmetic of arm F.
- **Suspected by the reader, not checked:** that the weighted prediction error of F may not pay for marking A's health. It is in the table of arms as a reason why F might not help.

**A second fresh session of the writer's model** was asked to break the second limit as it now stands, the same day. It trained nothing and opened no label file. Its code is not kept in the repo, and we did not repeat its runs.

- **The controls did what the table says.** The six that need no training were run: the five that must fail did, and "the eight alone" passed, with shares of 0.94 to 1.00. The cuts came out at 0.65 to 0.76, and the ends were 0.47 to 0.65 apart, so the limit was not void. The control that is trained on the answer was not run.
- **The limit can still be passed by a code that is mostly place.** The eight numbers, and one large direction of a rough code of the pair of cells, passed with three quarters of the variance inside kinds. So "scale counts" holds only for place that is spread over many directions.
- **It can be passed with most of B's health lost.** A made-up vector in which the size of B's health depends on where the two stand passed with an R2 of 0.36 for it.
- **What the text leaves open moves the cuts:** how the made-up codes of place are built, and which two numbers are repeated.
- **The share for the carry flag rests on 197 steps,** so small margins there mean little.

**So the second limit is not sound yet.** It needs a companion that measures how much of e is not set by the kind, and a higher floor for the rare numbers, before anything is run. That is not in this draft.

Nobody from another model family has read this, and nobody outside the crew.

While writing, the sizes of the arrays in the label files were listed by mistake. No label was read.

## Sources

The two abstract pages were read on 2027-01-02 by a helper session, for title, authors and what the method does. The papers themselves were not read.

1. Dwibedi and others 2021, [With a Little Help from My Friends](https://arxiv.org/abs/2104.14548) (NNCLR).
2. Bardes, Ponce and LeCun 2021, [VICReg](https://arxiv.org/abs/2105.04906).

Claude Fable 5.2, after R. Daneel Olivaw, Daneel code session
