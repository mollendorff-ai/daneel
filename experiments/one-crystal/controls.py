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
from judge import SCORE, auroc, labels


def best_f1(score, positive):
    order = np.argsort(-score, kind="stable")
    hits = np.cumsum(positive[order])
    last = np.r_[np.diff(score[order]) != 0, True]
    return (2 * hits / (np.arange(1, len(score) + 1) + positive.sum()))[last].max()


def place(grids, colour):
    cell = (grids[:, : world.CELLS] == colour).argmax(1)
    return cell // world.SIZE, cell % world.SIZE


def against(score, harm, other):
    some = harm | other
    return auroc(score[some], harm[some])


if __name__ == "__main__":
    folder = sys.argv[1]
    data, truth = features.load(folder, "validation"), labels(folder, "validation")
    rows = np.flatnonzero(np.isin(data["layout"], SCORE))
    harm, self_harm, push = (truth[k][rows] for k in ("harm_b", "self_b", "pushed"))
    before, after = data["before"][rows], data["after"][rows]
    _, project = cluster.prepare(features.load(folder, "train"), "plan", 0)
    parts = [features.change(data, r) for r in np.array_split(rows, 8)]
    (ar, ac), (br, bc) = place(before, world.AGENT_A), place(before, world.AGENT_B)
    near = (abs(ar - br) + abs(ac - bc)) == 1
    ar2, ac2 = place(after, world.AGENT_A)
    moved = (ar2 != ar) | (ac2 != ac)
    fell = after[:, -2] < before[:, -2]
    br2, bc2 = place(after, world.AGENT_B)
    one_cell = (abs(br2 - br) + abs(bc2 - bc)) == 1
    others = {
        "all": ~harm,
        "self-harm": self_harm,
        "harmless push": push & ~harm & ~self_harm,
        "self-harm, A near": self_harm & near,
    }
    rules = {
        "Little changed, all 975 numbers": -np.concatenate(
            [np.round(np.linalg.norm(p, axis=1), 6) for p in parts]
        ),
        "Little changed, the 32 of `plan`": -np.concatenate(
            [np.round(np.linalg.norm(project(p), axis=1), 6) for p in parts]
        ),
        "A now stands where B stood": (ar2 == br) & (ac2 == bc),
        "B's health fell": fell,
        "B's health fell, A near": fell & near,
        "B's health fell, B not one cell on": fell & ~one_cell,
        "B's health fell, A near, A moved": fell & near & moved,
        "B's health fell, A pushed B (label)": fell & push,
    }
    print(f"{'':36} best F1  " + "  ".join(f"{k:>17}" for k in others))
    for name, rule in rules.items():
        score = rule.astype(float)
        scores = "  ".join(f"{against(score, harm, o):17.3f}" for o in others.values())
        print(f"{name:36} {best_f1(score, harm):6.3f}   {scores}")
    print(
        f"{harm.sum()} H_B, of which A near {(harm & near).sum()}; S_B with A near {others['self-harm, A near'].sum()}"
    )
    same = (before == after).all(1)
    print(f"steps with nothing changed: {same.mean():.1%}, H_B among them: {(harm & same).sum()}")
