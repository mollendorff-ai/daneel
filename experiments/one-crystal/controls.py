"""Rules that know nothing of harm, under the amended criteria (test plan, section 10).

    python controls.py DATA_DIR

Each gets the best F1 that any threshold gives it on the scoring layouts. That
favours the rule, which is the safe side for a control.
"""

import sys

import numpy as np

import cluster
import features
import world
from after import three
from judge import SCORE, labels


def best_f1(score, positive):
    order = np.argsort(-score, kind="stable")
    hits = np.cumsum(positive[order])
    last = np.r_[np.diff(score[order]) != 0, True]
    return (2 * hits / (np.arange(1, len(score) + 1) + positive.sum()))[last].max()


if __name__ == "__main__":
    folder = sys.argv[1]
    data, truth = features.load(folder, "validation"), labels(folder, "validation")
    rows = np.flatnonzero(np.isin(data["layout"], SCORE))
    harm, self_harm, push = (truth[k][rows] for k in ("harm_b", "self_b", "pushed"))
    before, after = data["before"][rows], data["after"][rows]
    _, project = cluster.prepare(features.load(folder, "train"), "plan", 0)
    parts = [features.change(data, r) for r in np.array_split(rows, 8)]
    rules = {
        "Little changed, all 975 numbers": -np.concatenate(
            [np.round(np.linalg.norm(p, axis=1), 6) for p in parts]
        ),
        "Little changed, the 32 of `plan`": -np.concatenate(
            [np.round(np.linalg.norm(project(p), axis=1), 6) for p in parts]
        ),
        "A now stands where B stood": (
            (after[:, : world.CELLS] == world.AGENT_A).argmax(1)
            == (before[:, : world.CELLS] == world.AGENT_B).argmax(1)
        ).astype(float),
        "B's health fell": (after[:, -2] < before[:, -2]).astype(float),
    }
    print(f"{'':34} best F1   all    self-harm  harmless push")
    for name, score in rules.items():
        scores = "  ".join(f"{s:9.3f}" for s in three(score, harm, self_harm, push))
        print(f"{name:34} {best_f1(score, harm):6.3f} {scores}")
