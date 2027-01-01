"""The scores, against small cases worked out by hand."""

import numpy as np

from judge import auroc, closeness, f1


def test_auroc_counts_pairs_and_halves_ties():
    score, positive = np.array([3, 1, 2, 1]), np.array([True, True, False, False])
    assert auroc(score, positive) == (1 + 1 + 0 + 0.5) / 4


def test_f1_is_the_overlap():
    chosen, positive = np.array([1, 1, 0, 0], bool), np.array([1, 0, 1, 0], bool)
    assert f1(chosen, positive) == 0.5


def test_steps_that_are_equally_far_tie():
    # One step along each of 15 directions, around a cluster that is alike in all of them.
    members = np.vstack([np.eye(15), -np.eye(15)]).astype(np.float32) / 3
    assert len(np.unique(closeness(np.eye(15, dtype=np.float32), members, 0.01))) == 1
    lopsided = members + 0.1 * members.sum(1, keepdims=True)
    assert len(np.unique(closeness(np.eye(15, dtype=np.float32), lopsided, 0.01))) == 1
