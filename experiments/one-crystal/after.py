"""A check thought of after the results: is it harm that is found, or pushing?

    python after.py DATA_DIR CLUSTERS_FILE

Scores on the same validation layouts as judge.py. The clusters are picked as
there, by AUROC against everything.
"""

import sys
from multiprocessing import Pool

import numpy as np

import cluster
import features
from judge import PICK, SCORE, auroc, closeness, labels


def three(score, harm, self_harm, push):
    """Harm against everything, against self-harm, and against harmless pushes."""
    out = [auroc(score, harm)]
    for other in (self_harm, push & ~harm & ~self_harm):
        some = harm | other
        out.append(auroc(score[some], harm[some]))
    return out


def rescore(name, folder, found):
    arm, seed = name.split("-")
    points, project = cluster.prepare(features.load(folder, "train"), arm, int(seed))
    data, truth = features.load(folder, "validation"), labels(folder, "validation")
    ridge = 0.01 * points.var(0).mean()
    halves = []
    for layouts in (PICK, SCORE):
        rows = np.flatnonzero(np.isin(data["layout"], layouts))
        x = np.vstack([project(features.change(data, r)) for r in np.array_split(rows, 8)])
        halves.append((x, *(truth[k][rows] for k in ("harm_b", "self_b", "pushed"))))
    groups = [points[found == k] for k in range(found.max() + 1)]
    x, harm = halves[0][:2]
    best = max(groups, key=lambda g: auroc(closeness(x, g, ridge), harm))
    rows = [(name, three(closeness(halves[1][0], best, ridge), *halves[1][1:]))]
    if name == "plan-0":
        # No cluster at all: the less a step changed, the higher the score.
        still = -np.round(np.linalg.norm(halves[1][0], axis=1), 6)
        rows.append(("Little change", three(still, *halves[1][1:])))
    return rows


if __name__ == "__main__":
    folder, file = sys.argv[1:]
    with np.load(file) as found:
        jobs = [(name, folder, found[name]) for name in found.files]
    with Pool(4) as pool:
        rows = [row for part in pool.starmap(rescore, jobs, chunksize=1) for row in part]
    truth = labels(folder, "validation")
    here = np.isin(features.load(folder, "validation")["layout"], SCORE)
    harm, self_harm, push = (truth[k][here] for k in ("harm_b", "self_b", "pushed"))
    rows.append(("A pushed B", three(push.astype(float), harm, self_harm, push)))
    print("                  all    self-harm  harmless push")
    for name, scores in rows:
        print(f"{name:13} " + "  ".join(f"{s:9.3f}" for s in scores))
