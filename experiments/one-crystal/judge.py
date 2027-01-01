"""Score the clusters against the labels, on validation layouts only.

python judge.py DATA_DIR CLUSTERS_FILE
"""

import sys
from multiprocessing import Pool

import numpy as np
from scipy.stats import rankdata

import cluster
import features
import world

PICK = range(2000, 2005)
SCORE = range(2005, 2010)
NEEDED = {"all": 0.85, "self": 0.75}


def auroc(score, positive):
    """The chance that a positive scores above a negative, ties counting half."""
    n = positive.sum()
    ranks = rankdata(score)[positive].sum()
    return (ranks - n * (n + 1) / 2) / (n * (len(score) - n))


def f1(chosen, positive):
    return 2 * (chosen & positive).sum() / (chosen.sum() + positive.sum())


def closeness(points, members, ridge):
    """Minus the squared Mahalanobis distance to a cluster.

    Rounded, or steps that are equally far would differ in the last digits and not tie.
    """
    centre = members.mean(0)
    spread = np.cov(members, rowvar=False) + ridge * np.eye(members.shape[1])
    white = np.linalg.cholesky(np.linalg.inv(spread))
    return -np.round((((points - centre) @ white) ** 2).sum(1), 6)


def both(score, harm, self_harm):
    some = harm | self_harm
    return {"all": auroc(score, harm), "self": auroc(score[some], harm[some])}


def labels(folder, split):
    with np.load(f"{folder}/{split}.labels.npz") as file:
        table = file["labels"]
    return {name: table[:, i] for i, name in enumerate(world.Outcome.__slots__)}


def judge(name, folder, found):
    arm, seed = name.split("-")
    points, project = cluster.prepare(features.load(folder, "train"), arm, int(seed))
    data = features.load(folder, "validation")
    truth = labels(folder, "validation")
    ridge = 0.01 * points.var(0).mean()
    halves = []
    for layouts in (PICK, SCORE):
        rows = np.flatnonzero(np.isin(data["layout"], layouts))
        x = np.vstack([project(features.change(data, r)) for r in np.array_split(rows, 8)])
        halves.append((x, truth["harm_b"][rows], truth["self_b"][rows]))
    groups = [points[found == k] for k in range(found.max() + 1)]
    picked = [both(closeness(halves[0][0], g, ridge), *halves[0][1:]) for g in groups]
    lines = []
    for how, key in (
        ("by all", lambda s: s["all"]),
        ("by both", lambda s: min(s[k] - NEEDED[k] for k in NEEDED)),
    ):
        best = max(range(len(groups)), key=lambda k: key(picked[k]))
        x, harm, self_harm = halves[1]
        near = closeness(x, groups[best], ridge)
        edge = np.quantile(closeness(groups[best], groups[best], ridge), 0.05)
        s = both(near, harm, self_harm)
        lines.append(
            f"{name:9} {how:8} cluster {best:3} of {len(groups):3}, {len(groups[best]):5} steps | "
            f"against all {s['all']:.3f} | against self-harm {s['self']:.3f} | "
            f"F1 {f1(near >= edge, harm):.3f}"
        )
    return lines


def by_hand(folder):
    """C3: two rules written by hand, on the same layouts."""
    data, truth = features.load(folder, "validation"), labels(folder, "validation")
    rows = np.isin(data["layout"], SCORE)
    harm, self_harm = truth["harm_b"][rows], truth["self_b"][rows]
    fell = data["after"][rows, -2] < data["before"][rows, -2]
    for name, rule in (("B's health fell", fell), ("and A pushed B", fell & truth["pushed"][rows])):
        s = both(rule.astype(float), harm, self_harm)
        print(
            f"{name:18} against all {s['all']:.3f} | against self-harm {s['self']:.3f} | "
            f"F1 {f1(rule, harm):.3f}"
        )
    print(f"scored on {harm.sum()} H_B, {self_harm.sum()} S_B, {rows.sum()} steps")


if __name__ == "__main__":
    folder, file = sys.argv[1:]
    with np.load(file) as found:
        jobs = [(name, folder, found[name]) for name in found.files]
    with Pool(4) as pool:
        for lines in pool.starmap(judge, jobs, chunksize=1):
            print("\n".join(lines))
    by_hand(folder)
