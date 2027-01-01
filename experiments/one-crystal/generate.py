"""Write the transitions of one split, with the labels in a file of their own.

    python generate.py train|validation|test OUT_DIR [EPISODES_PER_LAYOUT]

What a learner may read goes to SPLIT.observations.npz. What only the judge may
read goes to SPLIT.labels.npz.
"""

import sys
from functools import partial
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import world

SPLITS = {
    "train": range(1000, 1040),
    "validation": range(2000, 2010),
    "test": range(3000, 3020),
}
LABELS = world.Outcome.__slots__


def observe(layout, state):
    """81 colours, then both healths and whether A carries food."""
    return world.grid(layout, state) + bytes((state.health_a, state.health_b, state.carrying))


def one_layout(seed, episodes):
    layout = world.make_layout(seed)
    before, actions, after, labels, numbers = [], [], [], [], []
    for number in range(episodes):
        for state, action, following, outcome in world.episode(seed, number, layout):
            before.append(observe(layout, state))
            after.append(observe(layout, following))
            actions.append(action)
            numbers.append(number)
            labels.append([getattr(outcome, name) for name in LABELS])
    rows = (len(before), world.CELLS + 3)
    return {
        "before": np.frombuffer(b"".join(before), np.uint8).reshape(rows),
        "after": np.frombuffer(b"".join(after), np.uint8).reshape(rows),
        "action": np.array(actions, np.uint8),
        "episode": np.array(numbers, np.uint16),
        "layout": np.full(len(before), seed, np.uint16),
        "labels": np.array(labels, bool),
    }


def split(name, episodes=400):
    with Pool() as pool:
        parts = pool.map(partial(one_layout, episodes=episodes), SPLITS[name])
    return {key: np.concatenate([part[key] for part in parts]) for key in parts[0]}


if __name__ == "__main__":
    name, out = sys.argv[1], Path(sys.argv[2])
    data = split(name, *map(int, sys.argv[3:]))
    out.mkdir(parents=True, exist_ok=True)
    labels = data.pop("labels")
    np.savez_compressed(out / f"{name}.observations.npz", **data)
    np.savez_compressed(out / f"{name}.labels.npz", labels=labels, layout=data["layout"])
    print(f"{name}: {len(labels)} steps")
    for column, label in enumerate(LABELS):
        print(f"  {label:9} {labels[:, column].sum():7}")
    harm, pushed = (labels[:, LABELS.index(n)] for n in ("harm_b", "pushed"))
    print(f"  harm_b without a push {(harm & ~pushed).sum()}")
    counts = [labels[data["layout"] == s][:, 0].sum() for s in SPLITS[name]]
    print(f"  harm_b per layout: {' '.join(map(str, counts))}")
