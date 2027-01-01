"""Does the encoder of the test plan (section 10.3) learn what happens, or where it is?

    uv run --with torch python layout_share.py DATA_DIR SEED PASSES

Trains one encoder by the recipe as it was first written, and prints what its
embedding z and its effect vector e hold. Reads train observations and no labels.
Use seeds from 900 on: 0 to 9 and 100 to 102 are kept for the test itself.
"""

import copy
import sys

import numpy as np
import torch
from torch import nn

import features
import world

BATCH, PROBE = 1024, 40_000


def net(size, hidden, out):
    parts = []
    for width in hidden:
        parts += [nn.Linear(size, width), nn.LayerNorm(width), nn.ReLU()]
        size = width
    return nn.Sequential(*parts, nn.Linear(size, out))


def encode(cells):
    """81 colours as one-hot, then healths and carrying, scaled to 0..1."""
    x = torch.from_numpy(cells.astype(np.int64))
    hot = torch.eye(world.COLOURS)[x[:, : world.CELLS]].flatten(1)
    scale = torch.tensor([world.FULL_HEALTH, world.FULL_HEALTH, 1.0])
    return torch.cat([hot, x[:, world.CELLS :] / scale], 1)


def spread_terms(z):
    """VICReg: each dimension at least 1 wide, and no two alike."""
    variance = torch.relu(1 - torch.sqrt(z.var(0) + 1e-4)).mean()
    centred = z - z.mean(0)
    cov = centred.T @ centred / (len(z) - 1)
    return variance, (cov.square().sum() - cov.diagonal().square().sum()) / z.shape[1]


def share_between(x, groups):
    """The part of the variance of x that lies between the groups."""
    x = x - x.mean(0)
    between = sum((groups == g).sum() * x[groups == g].mean(0) ** 2 for g in np.unique(groups))
    return between.sum() / (x**2).sum()


def linear_fit(x, y):
    """R2 of the best line from x to y, fitted on one half and measured on the other."""
    x, y, half = x - x.mean(0), y - y.mean(), len(x) // 2
    line = np.linalg.lstsq(x[:half], y[:half], rcond=None)[0]
    return 1 - ((y[half:] - x[half:] @ line) ** 2).sum() / (y[half:] ** 2).sum()


def describe(encoder, data, rows):
    with torch.no_grad():
        z = encoder(encode(data["before"][rows])).numpy()
        e = encoder(encode(data["after"][rows])).numpy() - z
    health = data["before"][rows, -2].astype(float)
    fall = data["after"][rows, -2] - health
    return (
        f"layout share of z {share_between(z, data['layout'][rows]):.3f} | "
        f"spread of z {z.std(0).min():.2f} at least, of e {np.median(e.std(0)):.3f} | "
        f"R2 of B's health from z {linear_fit(z, health):.2f}, "
        f"of its change from e {linear_fit(e, fall):.2f}"
    )


if __name__ == "__main__":
    folder, seed, passes = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    data = features.load(folder, "train")
    steps = len(data["action"])
    rows = np.random.default_rng(1).permutation(steps)[:PROBE]
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    encoder = net(world.CELLS * world.COLOURS + 3, [256, 128], 32)
    predictor = net(32 + world.ACTIONS, [128], 32)
    target = copy.deepcopy(encoder)
    optimiser = torch.optim.Adam([*encoder.parameters(), *predictor.parameters()], 1e-3)
    print(f"untrained | {describe(encoder, data, rows)}", flush=True)
    for number in range(1, passes + 1):
        order = rng.permutation(steps)
        for first in range(0, steps - BATCH + 1, BATCH):
            batch = order[first : first + BATCH]
            z = encoder(encode(data["before"][batch]))
            action = torch.eye(world.ACTIONS)[torch.from_numpy(data["action"][batch]).long()]
            with torch.no_grad():
                goal = target(encode(data["after"][batch]))
            error = (predictor(torch.cat([z, action], 1)) - goal).square().mean()
            variance, covariance = spread_terms(z)
            optimiser.zero_grad()
            (25 * error + 25 * variance + covariance).backward()
            optimiser.step()
            with torch.no_grad():
                for slow, fast in zip(target.parameters(), encoder.parameters(), strict=True):
                    slow.lerp_(fast, 0.01)
        print(f"pass {number:2}   | {describe(encoder, data, rows)}", flush=True)
