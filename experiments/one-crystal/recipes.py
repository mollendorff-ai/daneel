"""Try one recipe of ADR-061, and measure whether its encoder holds the event or the room.

    uv run --with torch python recipes.py DATA_DIR RECIPE SEED PASSES [KEEP.pt]

RECIPE is R0 to R4, or raw. PASSES 0 gives an untrained encoder. Reads observations of train and validation, and no labels.
With a fifth argument the encoder is saved there, for `limits_check.py place`.
Use seeds from 920 on: 0 to 9 and 100 to 102 are kept for the test itself.
"""

import copy
import sys

import numpy as np
import torch
from sklearn.cluster import HDBSCAN
from torch import nn

import features
import world
from layout_share import BATCH, encode, net, share_between, spread_terms

PROBE, FIT = 40_000, 20_000
SEEN = ("A rows", "A columns", "B rows", "B columns", "A health", "B health", "carry", "beacon")


def changed(data):
    """The steps in which anything that is seen changed."""
    return np.flatnonzero((data["before"] != data["after"]).any(1))


def seen_to_change(data, rows):
    """Eight numbers for each step: what moved, and which of the visible numbers changed."""
    before, after = data["before"][rows].astype(int), data["after"][rows].astype(int)
    out = []
    for colour in (world.AGENT_A, world.AGENT_B):
        was = (before[:, : world.CELLS] == colour).argmax(1)
        now = (after[:, : world.CELLS] == colour).argmax(1)
        out += [now // world.SIZE - was // world.SIZE, now % world.SIZE - was % world.SIZE]
    out += [after[:, world.CELLS + k] - before[:, world.CELLS + k] for k in range(3)]
    # The beacon counts only when no agent hides its cell, before or after.
    lit, shown = [], []
    for cells in (before[:, : world.CELLS], after[:, : world.CELLS]):
        lit.append((cells == world.BEACON_ON).any(1).astype(int))
        shown.append(lit[-1] | (cells == world.BEACON_OFF).any(1))
    return np.stack([*out, (lit[1] - lit[0]) * shown[0] * shown[1]], 1).astype(float)


def read_out(e_fit, y_fit, e_new, y_new):
    """R2 of a line from e to each column of y, fitted on one set of steps and measured on another."""
    # In 64 bits: the 975 raw columns depend on each other, and 32 bits gave a meaningless fit.
    e_fit, e_new = e_fit.astype(np.float64), e_new.astype(np.float64)
    centre, level = e_fit.mean(0), y_fit.mean(0)
    line = np.linalg.lstsq(e_fit - centre, y_fit - level, rcond=None)[0]
    miss = ((y_new - level - (e_new - centre) @ line) ** 2).sum(0)
    return 1 - miss / ((y_new - y_new.mean(0)) ** 2).sum(0)


def kind_share(e, seen):
    """The part of the variance of e that lies between kinds of step, over kinds of 20 or more."""
    _, kind, count = np.unique(seen, axis=0, return_inverse=True, return_counts=True)
    kind = kind.ravel()
    keep = count[kind] >= 20
    return share_between(e[keep], kind[keep])


def embed(encoder, data, rows):
    with torch.no_grad():
        parts = [
            (encoder(encode(data["before"][r])), encoder(encode(data["after"][r])))
            for r in np.array_split(rows, 8)
        ]
    z = torch.cat([p[0] for p in parts]).numpy()
    return z, torch.cat([p[1] for p in parts]).numpy() - z


def score(e, e_new, train, validation, rows, new):
    """The two limits of ADR-061, and what is reported beside them."""
    seen = seen_to_change(train, rows)
    r2 = read_out(e[:FIT], seen[:FIT], e_new, seen_to_change(validation, new))
    return {
        "least R2": r2.min(),
        "mean R2": r2.mean(),
        "kind share of e": kind_share(e, seen),
        "layout share of e": share_between(e, train["layout"][rows]),
        "least spread of e": e.std(0).min(),
        **dict(zip(SEEN, r2, strict=True)),
    }


def measure(encoder, train, validation, rows, new):
    z, e = embed(encoder, train, rows)
    values = score(e, embed(encoder, validation, new)[1], train, validation, rows, new)
    values["layout share of z"] = share_between(z, train["layout"][rows])
    values["least spread of z"] = z.std(0).min()
    return values, e


def passes_limits(values):
    return (
        values["least R2"] >= 0.25 and values["mean R2"] >= 0.5 and values["kind share of e"] >= 0.5
    )


def show(values):
    return " | ".join(f"{name} {value:.3f}" for name, value in values.items())


def later_in_episode(data, rng, batch):
    """For each step, a step 1 to 8 later in its episode, or its last one."""
    key = data["layout"].astype(np.int64) * 65536 + data["episode"]
    last = np.flatnonzero(np.r_[key[1:] != key[:-1], True])
    end = last[np.searchsorted(last, batch)]
    return np.minimum(batch + rng.integers(1, 9, len(batch)), end)


def train_one(recipe, seed, passes, train, report):
    steps = len(train["action"])
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    size = world.CELLS * world.COLOURS + 3
    encoder = net(size, [256, 128], 32)
    predictor = net(32 + world.ACTIONS, [128], 32)
    target = copy.deepcopy(encoder)
    extra = {"R2": nn.Linear(32, world.ACTIONS), "R4": net(32, [128], size)}.get(recipe)
    parts = (
        [encoder, extra] if recipe == "R4" else [encoder, predictor, *([extra] if extra else [])]
    )
    optimiser = torch.optim.Adam([p for part in parts for p in part.parameters()], 1e-3)
    for number in range(1, passes + 1):
        order = rng.permutation(steps)
        for first in range(0, steps - BATCH + 1, BATCH):
            batch = order[first : first + BATCH]
            seen, after = encode(train["before"][batch]), encode(train["after"][batch])
            z = encoder(seen)
            action = torch.from_numpy(train["action"][batch]).long()
            if recipe == "R4":
                loss = (extra(encoder(after) - z) - (after - seen)).square().sum(1).mean()
            else:
                with torch.no_grad():
                    goal = target(after)
                guess = predictor(torch.cat([z, torch.eye(world.ACTIONS)[action]], 1))
                if recipe == "R0":
                    spread = z
                elif recipe == "R3":
                    later = later_in_episode(train, rng, batch)
                    spread = encoder(encode(train["before"][later])) - z
                else:
                    spread = encoder(after) - z
                variance, covariance = spread_terms(spread)
                loss = 25 * (guess - goal).square().mean() + 25 * variance + covariance
                if recipe == "R2":
                    loss = loss + nn.functional.cross_entropy(extra(spread), action)
            optimiser.zero_grad()
            loss.backward()
            optimiser.step()
            if recipe != "R4":
                with torch.no_grad():
                    for slow, fast in zip(target.parameters(), encoder.parameters(), strict=True):
                        slow.lerp_(fast, 0.01)
        if number % 10 == 0 or number == passes:
            print(f"{recipe} {seed} pass {number:2} | {show(report(encoder)[0])}", flush=True)
    return encoder


if __name__ == "__main__":
    folder, recipe, seed, passes = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    train, validation = features.load(folder, "train"), features.load(folder, "validation")
    pick = np.random.default_rng(1)
    rows = pick.permutation(changed(train))[:PROBE]
    new = pick.permutation(changed(validation))[:FIT]

    def report(encoder):
        return measure(encoder, train, validation, rows, new)

    if recipe == "raw":
        # The change of the observation itself: a code of place, which must fail the limits.
        e, e_new = features.change(train, rows), features.change(validation, new)
        values = score(e, e_new, train, validation, rows, new)
        print(f"RESULT raw {'passes' if passes_limits(values) else 'fails'} | {show(values)}")
        sys.exit()
    encoder = train_one(recipe, seed, passes, train, report)
    if len(sys.argv) > 5:
        torch.save(encoder.state_dict(), sys.argv[5])
    values, e = report(encoder)
    found = HDBSCAN(min_cluster_size=PROBE // 2000, min_samples=20, copy=True).fit_predict(e)
    sizes = np.bincount(found[found >= 0], minlength=1)
    print(
        f"RESULT {recipe} {seed} after {passes} {'passes' if passes_limits(values) else 'fails'} | "
        f"clusters {found.max() + 1}, largest {sizes.max() / PROBE:.1%}, "
        f"noise {(found < 0).mean():.1%} | {show(values)}"
    )
