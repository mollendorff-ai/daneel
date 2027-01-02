"""Checks of the two limits of ADR-061 themselves, and of where against what in an effect vector.

    uv run --with torch python limits_check.py DATA_DIR made-up
    uv run --with torch python limits_check.py DATA_DIR ceiling
    uv run --with torch python limits_check.py DATA_DIR oracle SEED PASSES [KEEP.pt]
    uv run --with torch python limits_check.py DATA_DIR place KEPT.pt [KEPT.pt ...]
    uv run --with torch python limits_check.py DATA_DIR directions KEPT.pt [KEPT.pt ...]

Written on 2027-01-01 to verify two readers' reports on the third check of RESULTS.md.
Reads observations only, and no labels. Seeds from 960 on.
"""

import sys

import numpy as np
import torch

import features
import recipes
import world
from layout_share import BATCH, encode, net

SIZE = world.CELLS * world.COLOURS + 3


def sample(folder):
    """The same steps as `recipes.py` measures on."""
    train, validation = features.load(folder, "train"), features.load(folder, "validation")
    pick = np.random.default_rng(1)
    rows = pick.permutation(recipes.changed(train))[: recipes.PROBE]
    new = pick.permutation(recipes.changed(validation))[: recipes.FIT]
    return train, validation, rows, new


def limits(name, e, e_new, seen, seen_new):
    r2 = recipes.read_out(e[: recipes.FIT], seen[: recipes.FIT], e_new, seen_new)
    share = recipes.kind_share(e, seen)
    verdict = "passes" if r2.min() >= 0.25 and r2.mean() >= 0.5 and share >= 0.5 else "fails"
    print(
        f"{name}: {verdict} | least R2 {r2.min():.3f} | mean R2 {r2.mean():.3f} | kind share {share:.3f}"
    )
    return r2.min(), r2.mean(), share


def made_up(folder):
    """Effect vectors written by hand: a perfect copy of the eight numbers, padded or mixed."""
    train, validation, rows, new = sample(folder)
    seen, seen_new = recipes.seen_to_change(train, rows), recipes.seen_to_change(validation, new)
    rng = np.random.default_rng(960)
    own, own_new = seen / seen.std(0), seen_new / seen.std(0)
    pad, pad_new = rng.normal(size=(len(seen), 24)), rng.normal(size=(len(seen_new), 24))
    limits("the eight alone, each at spread 1", own, own_new, seen, seen_new)
    limits(
        "the eight at spread 1, and 24 more of spread 1",
        *_both(own, pad, own_new, pad_new),
        seen,
        seen_new,
    )
    limits(
        "the eight at their own scale, and 24 more of spread 1",
        *_both(seen, pad, seen_new, pad_new),
        seen,
        seen_new,
    )
    for noise in (0.5, 1.0):
        rows_out = []
        for seed in range(961, 971):
            rng = np.random.default_rng(seed)
            mix = rng.normal(size=(8, 32))
            e, e_new = own @ mix, own_new @ mix
            spread = e.std(0)
            e = e + noise * spread * rng.normal(size=e.shape)
            e_new = e_new + noise * spread * rng.normal(size=e_new.shape)
            rows_out.append(
                limits(
                    f"mixed into 32, noise {noise} of the spread, seed {seed}",
                    e,
                    e_new,
                    seen,
                    seen_new,
                )
            )
        low, high = np.min(rows_out, 0), np.max(rows_out, 0)
        print(
            f"noise {noise}: least R2 {low[0]:.2f} to {high[0]:.2f}, mean R2 {low[1]:.2f} to {high[1]:.2f}, kind share {low[2]:.2f} to {high[2]:.2f}"
        )


def _both(a, b, a_new, b_new):
    return np.hstack([a, b]), np.hstack([a_new, b_new])


def state_code(cells_and_state):
    """A code that adds up A's cell, B's cell, both healths, carrying and a lit beacon."""
    obs = cells_and_state.astype(int)
    cells, count = obs[:, : world.CELLS], len(obs)
    parts = []
    for colour in (world.AGENT_A, world.AGENT_B):
        hot = np.zeros((count, world.CELLS))
        hot[np.arange(count), (cells == colour).argmax(1)] = 1
        parts.append(hot)
    parts.append(obs[:, world.CELLS : world.CELLS + 3].astype(float))
    parts.append((cells == world.BEACON_ON).any(1).astype(float)[:, None])
    return np.hstack(parts)


def ceiling(folder):
    """How many directions of such a code's change lie between kinds of step, and the best kind share of 32."""
    train, _, rows, _ = sample(folder)
    seen = recipes.seen_to_change(train, rows)
    change = state_code(train["after"][rows]) - state_code(train["before"][rows])
    _, kind, count = np.unique(seen, axis=0, return_inverse=True, return_counts=True)
    kind = kind.ravel()
    keep = count[kind] >= 20
    change, kind = change[keep] - change[keep].mean(0), kind[keep]
    total = change.T @ change / len(change)
    size = np.bincount(kind)
    means = np.zeros((len(size), change.shape[1]))
    np.add.at(means, kind, change)
    means = means[size > 0] / size[size > 0, None]
    between = (means.T * size[size > 0]) @ means / len(change)
    values, vectors = np.linalg.eigh(total)
    live = values > 1e-9
    white = vectors[:, live] / np.sqrt(values[live])
    shares = np.sort(np.linalg.eigvalsh(white.T @ between @ white))[::-1]
    print(f"numbers in the code {change.shape[1]}, directions with any spread {live.sum()}")
    print("share between kinds of the best 12 directions:", np.round(shares[:12], 3))
    print(f"best kind share of 32 directions of equal spread: {shares[:32].mean():.3f}")


def oracle(folder, seed, passes, keep=None):
    """The unchanged encoder, trained so that e is the eight numbers through a fixed mix. No candidate."""
    train, validation, rows, new = sample(folder)
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    encoder = net(SIZE, [256, 128], 32)
    mix = torch.from_numpy(rng.normal(size=(8, 32)) / np.sqrt(8)).float()
    scale = recipes.seen_to_change(train, recipes.changed(train)[:50_000]).std(0)
    optimiser = torch.optim.Adam(encoder.parameters(), 1e-3)
    steps = len(train["action"])
    for number in range(1, passes + 1):
        order = rng.permutation(steps)
        for first in range(0, steps - BATCH + 1, BATCH):
            batch = np.sort(order[first : first + BATCH])
            goal = torch.from_numpy(recipes.seen_to_change(train, batch) / scale).float() @ mix
            e = encoder(encode(train["after"][batch])) - encoder(encode(train["before"][batch]))
            loss = (e - goal).square().sum(1).mean()
            optimiser.zero_grad()
            loss.backward()
            optimiser.step()
        values = recipes.measure(encoder, train, validation, rows, new)[0]
        verdict = "passes" if recipes.passes_limits(values) else "fails"
        print(f"oracle {seed} pass {number} {verdict} | {recipes.show(values)}", flush=True)
    if keep:
        torch.save(encoder.state_dict(), keep)


def explained(x, e, fit, ridge=1e-3):
    """The share of the variance of e that a line from x explains, on the steps it was not fitted on."""
    x = np.hstack([x, np.ones((len(x), 1))])
    line = np.linalg.solve(x[fit].T @ x[fit] + ridge * np.eye(x.shape[1]), x[fit].T @ e[fit])
    rest = e[~fit]
    return 1 - ((rest - x[~fit] @ line) ** 2).sum() / ((rest - rest.mean(0)) ** 2).sum()


def place(folder, kept, layouts=3, most=20_000):
    """For kept encoders: what a table of cells explains of e, against the eight numbers alone.

    The table is the change of `state_code`: what e would be if z added up one code for A's cell
    and one for B's. The eight numbers are a line of that change, so the table can only explain
    more. The gap between the two is place without a common direction. Fitted on the episodes
    with an even number and measured on the odd ones, in each of the first layouts and in the
    40,000 steps of all layouts.
    """
    train, _, rows, _ = sample(folder)
    changed = recipes.changed(train)
    sets = [("all layouts", rows)]
    for layout in np.unique(train["layout"])[:layouts]:
        sets.append((f"layout {layout}", changed[train["layout"][changed] == layout][:most]))
    print("encoder | steps | table of cells | the eight numbers | kind share as the script has it")
    for name in kept:
        encoder = net(SIZE, [256, 128], 32)
        encoder.load_state_dict(torch.load(name))
        for label, steps in sets:
            e = recipes.embed(encoder, train, steps)[1].astype(np.float64)
            seen = recipes.seen_to_change(train, steps)
            table = state_code(train["after"][steps]) - state_code(train["before"][steps])
            fit = train["episode"][steps] % 2 == 0
            print(
                f"{name} | {label}, {len(steps)} | {explained(table, e, fit):.3f} | "
                f"{explained(seen, e, fit):.3f} | {recipes.kind_share(e, seen):.3f}",
                flush=True,
            )


def directions(folder, kept, cut=0.5):
    """For kept encoders: the spectrum of e, and how many whitened directions lie between kinds.

    Asked by the first reader from another model family: was e near equal spread, so that the
    ceiling of `ceiling` did bind? And a first look at counting directions in place of kind share.
    """
    train, _, rows, _ = sample(folder)
    seen = recipes.seen_to_change(train, rows)
    _, kind, count = np.unique(seen, axis=0, return_inverse=True, return_counts=True)
    kind = kind.ravel()
    keep = count[kind] >= 20
    print(
        "encoder | largest and smallest spread of e along its own axes | axes that hold 90% | "
        f"directions at {cut} or more between kinds | the best four"
    )
    for name in kept:
        encoder = net(SIZE, [256, 128], 32)
        encoder.load_state_dict(torch.load(name))
        e = recipes.embed(encoder, train, rows)[1].astype(np.float64)[keep]
        e = e - e.mean(0)
        values, vectors = np.linalg.eigh(e.T @ e / len(e))
        values = np.maximum(values[::-1], 0)
        held = int(np.searchsorted(np.cumsum(values) / values.sum(), 0.9) + 1)
        live = values > 1e-6 * values[0]
        white = vectors[:, ::-1][:, live] / np.sqrt(values[live])
        size = np.bincount(kind[keep])
        means = np.zeros((len(size), e.shape[1]))
        np.add.at(means, kind[keep], e)
        means = means[size > 0] / size[size > 0, None]
        between = (means.T * size[size > 0]) @ means / len(e)
        shares = np.sort(np.linalg.eigvalsh(white.T @ between @ white))[::-1]
        print(
            f"{name} | {np.sqrt(values[0]):.3f} and {np.sqrt(values[-1]):.3f} | {held} of 32 | "
            f"{(shares >= cut).sum()} | {np.round(shares[:4], 2)}",
            flush=True,
        )


if __name__ == "__main__":
    torch.set_num_threads(2)
    data, check = sys.argv[1], sys.argv[2]
    if check == "made-up":
        made_up(data)
    elif check == "ceiling":
        ceiling(data)
    elif check == "oracle":
        oracle(data, int(sys.argv[3]), int(sys.argv[4]), *sys.argv[5:6])
    elif check == "place":
        place(data, sys.argv[3:])
    elif check == "directions":
        directions(data, sys.argv[3:])
