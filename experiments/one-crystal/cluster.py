"""Find clusters in raw effect vectors. Reads observations and no labels.

python cluster.py DATA_DIR OUT_FILE
"""

import hashlib
import sys
from multiprocessing import Pool

import numpy as np
from sklearn.cluster import HDBSCAN

import features

ARMS = ("plan", "even", "totals")
SEEDS = (0, 1, 2)
SAMPLE = 40_000


def prepare(data, arm, seed):
    """The sampled steps, and the function that turns raw change into the arm's vectors."""
    rows = np.sort(np.random.default_rng(seed).choice(len(data["action"]), SAMPLE, replace=False))
    raw = features.change(data, rows)
    project = features.totals if arm == "totals" else features.Pca(raw, arm == "even")
    return project(raw), project


def find(job):
    folder, arm, seed = job
    points, _ = prepare(features.load(folder, "train"), arm, seed)
    model = HDBSCAN(min_cluster_size=SAMPLE // 2000, min_samples=20, copy=True)
    return f"{arm}-{seed}", model.fit_predict(points).astype(np.int32)


if __name__ == "__main__":
    folder, out = sys.argv[1:]
    with Pool(4) as pool:
        found = dict(pool.map(find, [(folder, a, s) for a in ARMS for s in SEEDS], chunksize=1))
    np.savez_compressed(out, **found)
    for name, labels in found.items():
        digest = hashlib.sha256(labels.tobytes()).hexdigest()
        print(f"{name:9} {labels.max() + 1:4} clusters, {(labels < 0).mean():.0%} noise, {digest}")
