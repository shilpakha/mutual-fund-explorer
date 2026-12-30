import numpy as np
import pandas as pd
import pytest

from features import calculate_features, price_table


def test_known_prices_give_known_features():
    days = pd.date_range("2024-01-31", "2025-01-31", freq="ME")
    steady = np.linspace(100, 110, 13)
    bumpy = [100, 120, 90, 100, 110, 115, 120, 125, 130, 120, 125, 130, 110]
    result = calculate_features(pd.DataFrame({1: steady, 2: bumpy, 3: steady * 2}, index=days))
    assert result.loc[1, "yearly_return"] == pytest.approx(10, abs=0.1)
    assert result.loc[1, "largest_fall"] == 0
    assert result.loc[2, "largest_fall"] == pytest.approx(-25)  # 120 down to 90
    assert result.loc[2, "worst_month"] == pytest.approx(-25)
    assert result.loc[2, "volatility"] > result.loc[1, "volatility"]
    # Doubling every price changes nothing about how a fund behaves.
    assert result.loc[3, "volatility"] == pytest.approx(result.loc[1, "volatility"])


def test_market_link_compares_with_the_other_funds():
    rng = np.random.default_rng(0)
    moves = rng.normal(0, 0.01, 200)
    days = pd.bdate_range("2025-01-01", periods=200)
    prices = pd.DataFrame({1: moves, 2: moves, 3: -moves / 2}, index=days)
    result = calculate_features(100 * (1 + prices).cumprod())
    assert result.loc[1, "market_link"] == pytest.approx(1)
    assert result.loc[3, "market_link"] == pytest.approx(-1)


def test_weekend_prices_are_left_out():
    days = pd.to_datetime(["2026-01-02", "2026-01-03", "2026-01-05"])
    prices = pd.DataFrame({"code": [1, 1, 1, 2, 2], "date": [*days, days[0], days[2]], "nav": [10, 11, 12, 20, 21]})
    assert price_table(prices).index.tolist() == [days[0], days[2]]
