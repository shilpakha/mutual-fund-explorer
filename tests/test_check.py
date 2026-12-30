import pandas as pd

from check import find_blips, find_problems, growth_by_category

DAYS = pd.to_datetime(["2026-01-01", "2026-01-02", "2026-01-30"])


def test_finds_jumps_and_gaps_within_each_fund():
    prices = pd.DataFrame({"code": [1, 1, 1, 2, 2], "date": [*DAYS, *DAYS[:2]], "nav": [100, 50, 50, 900, 901]})
    found = find_problems(prices)
    assert found["code"].tolist() == [1, 1]  # a halved price, then a 28-day gap


def test_finds_a_blip_that_is_small_but_strange_for_the_fund():
    calm = [100 * 1.0002**day for day in range(30)]
    calm[15] *= 0.995
    prices = pd.DataFrame({"code": 1, "date": pd.date_range("2026-01-01", periods=30), "nav": calm})
    assert find_blips(prices)["date"].tolist() == [pd.Timestamp("2026-01-16")]


def test_growth_starts_at_100_and_uses_the_middle_fund():
    prices = pd.DataFrame({"code": [1, 1, 2, 2, 3, 3], "date": [*DAYS[:2]] * 3, "nav": [10, 11, 50, 60, 20, 80]})
    funds = pd.DataFrame({"code": [1, 2, 3], "category": ["A"] * 3})
    growth = growth_by_category(funds, prices)["A"]
    assert growth.round(6).tolist() == [100, 120]
