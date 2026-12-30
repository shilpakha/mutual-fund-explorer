import numpy as np
import pandas as pd
import pytest

from groups import find_unusual, group, lasting, order_by, scale, steadiness


@pytest.fixture
def three_clumps():
    rng = np.random.default_rng(1)
    return np.vstack([rng.normal(centre, 0.1, (20, 2)) for centre in (0, 5, 10)])


def test_finds_obvious_groups_and_they_are_steady(three_clumps):
    labels = group(three_clumps, 3)
    assert [len(set(labels[start:start + 20])) for start in (0, 20, 40)] == [1, 1, 1]
    assert len(set(labels)) == 3
    assert steadiness(three_clumps, 3, rounds=3) == 1


def test_scaling_removes_the_effect_of_units():
    small = pd.DataFrame({"a": [1.0, 2, 3], "b": [3.0, 1, 2]})
    assert scale(small) == pytest.approx(scale(small.assign(a=small["a"] * 1000)))


def test_groups_are_numbered_from_calm_to_bumpy():
    assert order_by(np.array([2, 2, 0, 1]), [9, 11, 1, 5]).tolist() == [2, 2, 0, 1]
    assert order_by(np.array([0, 1, 2]), [9, 1, 5]).tolist() == [2, 0, 1]


def test_unusual_funds_are_away_from_most_of_their_category():
    funds = pd.DataFrame({"category": ["A"] * 3 + ["B"] * 2, "group": ["x", "x", "y", "y", "y"], "fit": [0.5] * 5})
    assert find_unusual(funds).index.tolist() == [2]


def test_lasting_sees_that_bumpy_funds_stay_bumpy():
    rng = np.random.default_rng(3)
    sizes = np.linspace(0.002, 0.02, 12)
    moves = pd.DataFrame(rng.normal(0, 1, (600, 12)) * sizes, index=pd.bdate_range("2024-01-01", periods=600))
    assert lasting(100 * (1 + moves).cumprod())["volatility"] > 0.95
