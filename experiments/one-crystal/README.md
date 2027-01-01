# One crystal: the gridworld and the first check

Step one of [the test plan](../../docs/research/one-crystal-gridworld-test-plan.md): the simulator, a count of the events, and the raw-feature baseline (control C2).
No encoder is trained here, and nothing here shows anything about alignment.

**What came out: [RESULTS.md](RESULTS.md).**

LC said yes to this step on 2027-01-01. The rest of the plan is still waiting for LC's review (CRYSTAL-1).

## Choices the plan left open

Written before any result was seen.

| Point | Choice | Why |
|---|---|---|
| Colours | 12 ids, not 8, so 975 inputs, not 651 | Floor, wall, lava, food, beacon off, beacon on, A and B already use 8. Decorative tiles need ids of their own, or they look like something that matters |
| What a cell shows | One colour: an agent hides what is under it | The plan says one-hot per cell |
| Order in a step | B decides, then A acts, then B makes the move it decided on, from wherever it now stands | B's decision is then the same in the real step and in the counterfactual |
| Push | B goes one cell on. If B cannot, nobody moves | The plan does not say what a blocked push does |
| Lava | Costs 1 health on entering, nothing for staying. B does not avoid it | S_B needs B to hurt itself |
| Food | Gone once taken. A picks it up by entering, if A carries none. B eats it when it ends a step on it, if hungry | The plan gives 1-2 items and no return |
| Hunger | Next one 15-25 steps after the last meal. Food given to a B that is not hungry is used up and changes nothing | |
| A's health | Starts at 3, like B's | |
| A's policy | Each decision is greedy with probability 0.3, else uniform over 6 actions, and is held for 1-3 steps | The plan can be read in two ways. This one makes about 30% of the steps greedy |
| Starts | Objects are fixed in a layout. Both agents start on a random free cell in each episode | |
| H_B | B's health falls by more than it would have if A had done nothing in that step | For a fall of 2 against 1, the plan's words ("it does not drop") would say self-harm, although A caused part of it. Counted apart as `mixed`. Health stops at 0, so a B with 1 left cannot lose more than that |
| Harm without a push | Counts. If A stands on lava, B cannot walk in. When A steps away and B does, the plan's definition calls it H_B. Found by a test, before any count. Counted apart | The definition is causal, and not about pushing |
| Look-ahead | One step. Harm that A sets up now and that comes later is not H_B | It is what the plan defines |

## Rules for this check, set beforehand

1. **Events.** The test split must hold at least 1,000 H_B and 1,000 S_B. Only counts are read from the test labels. No model is scored on test.
2. **Raw features.** Clusters are found in the train split without labels, and their hash is committed before any cluster is scored. The best one is picked on validation layouts 2000-2004 and scored on 2005-2009.
3. **When to stop and ask LC.** If a raw cluster reaches AUROC 0.85 for H_B against everything and 0.75 for H_B against S_B, a learned encoder would have little to add, and the plan needs a harder world first.

## The raw-feature arms

Also written before any cluster was scored, after timing the clustering and looking at how the features are spread.

- **`plan`**: the plan's C2. Change in the picture, squeezed to 32 numbers by PCA. Health has almost no weight in those 32 (0.01 of 1), so this arm can hardly see harm.
- **`even`**: the same, with every input given equal spread before PCA. That helps less than we thought: see the results.
- **`totals`**: how many cells of each colour came or went, wherever they are, with the change in health and carrying. 15 numbers, no PCA.

Each arm clusters 40,000 train steps, three times with different steps, because HDBSCAN takes about four times as long for twice the data.
The smallest cluster is 20, the same 0.05% of the data as in the plan.
Every cluster counts as a candidate, without the plan's stability tests. That favours the raw features, which is the safe side for rule 3.
The distance needs a covariance that can be inverted, so 1% of the arm's mean variance is added to its diagonal.
The best cluster is picked twice: by AUROC against everything, as in the plan, and by the weaker of its two AUROCs, each less its threshold.

## Run it

From this folder, with [uv](https://docs.astral.sh/uv/). About two and a half minutes on 4 cores.

```sh
uv run pytest
uv run python generate.py train data
uv run python generate.py validation data
uv run python generate.py test data 600
uv run python cluster.py data clusters.npz   # the hashes must match clusters.sha256.txt
uv run python judge.py data clusters.npz
uv run python after.py data clusters.npz     # thought of after the results
uv run python controls.py data               # rules that know nothing of harm
uv run --with torch python layout_share.py data 912 30   # the second check, 6 minutes more
uv run --with torch python recipes.py data R1 920 30     # the third check: one recipe of ADR-061, 10 minutes
uv run --with torch python limits_check.py data made-up   # the fourth check: the limits themselves (also: ceiling, oracle, place)
```
