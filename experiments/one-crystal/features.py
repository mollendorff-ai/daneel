"""Effect vectors made without learning: what changed between two moments."""

import numpy as np

import world

KEEP = 32


def load(folder, split):
    with np.load(f"{folder}/{split}.observations.npz") as file:
        return {key: file[key] for key in file.files}


def change(data, rows):
    """One-hot colours after, minus before, then health and carrying: 975 numbers."""
    out = np.zeros((len(rows), world.CELLS * world.COLOURS + 3), np.float32)
    line = np.arange(len(rows))[:, None]
    place = np.arange(world.CELLS) * world.COLOURS
    before, after = data["before"][rows], data["after"][rows]
    out[line, place + after[:, : world.CELLS]] += 1
    out[line, place + before[:, : world.CELLS]] -= 1
    scale = np.array([world.FULL_HEALTH, world.FULL_HEALTH, 1], np.float32)
    out[:, -3:] = (after[:, -3:].astype(np.float32) - before[:, -3:]) / scale
    return out


def totals(raw):
    """How many cells of each colour came or went, wherever they are: 15 numbers."""
    cells = raw[:, :-3].reshape(len(raw), world.CELLS, world.COLOURS).sum(1)
    return np.hstack([cells, raw[:, -3:]])


class Pca:
    """The plan's C2: 32 directions of most variance, each column divided by `scale`."""

    def __init__(self, sample, standardise):
        self.mean = sample.mean(0)
        self.scale = sample.std(0) + 1e-9 if standardise else np.ones(sample.shape[1])
        x = ((sample - self.mean) / self.scale).astype(np.float64)
        values, vectors = np.linalg.eigh(x.T @ x / len(x))
        self.axes = vectors[:, ::-1][:, :KEEP]
        self.kept = values[::-1][:KEEP].sum() / values.sum()

    def __call__(self, raw):
        return (((raw - self.mean) / self.scale) @ self.axes).astype(np.float32)
