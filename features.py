"""Step 2: describe each fund's five years with a few numbers, called features.

Run:  .venv\\Scripts\\python features.py
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from check import load
from collect import DATA

FEATURES = ["yearly_return", "volatility", "largest_fall", "worst_month", "market_link"]
SHOWN = {"Small Cap": "#8a2f43", "Large Cap": "#16243a", "Equity Savings": "#2f7d6b", "Gilt": "#7a5ba6", "Liquid": "#b0761b"}


def price_table(prices):
    """One row per trading day, one column per fund.

    Liquid funds also publish weekend prices. Keeping only the days when nearly all funds
    have a price means every fund is measured on the same days.
    """
    table = prices.pivot(index="date", columns="code", values="nav").sort_index()
    trading_day = table.notna().mean(axis=1) >= 0.9
    return table.ffill()[trading_day].dropna()


def calculate_features(table):
    """Return one row of features per fund. All are percentages except market_link."""
    years = (table.index[-1] - table.index[0]).days / 365.25
    daily = table.pct_change().iloc[1:]
    days_per_year = len(daily) / years
    # Whole calendar months only: a part month at either end is not comparable.
    month_end = table.groupby(table.index.to_period("M")).last()
    monthly = month_end.pct_change().iloc[1:-1]
    # The average move of all the other funds stands in for "the market".
    others = daily.rsub(daily.sum(axis=1), axis=0) / (daily.shape[1] - 1)
    return pd.DataFrame({
        "yearly_return": 100 * ((table.iloc[-1] / table.iloc[0]) ** (1 / years) - 1),
        "volatility": 100 * daily.std() * np.sqrt(days_per_year),
        "largest_fall": 100 * (table / table.cummax() - 1).min(),
        "worst_month": 100 * monthly.min(),
        "market_link": daily.corrwith(others),
    })[FEATURES]


def draw(result):
    figure, axes = plt.subplots(figsize=(10, 5.8))
    rest = result[~result["category"].isin(SHOWN)]
    axes.scatter(rest["volatility"], rest["yearly_return"], color="#c9ced6", s=26, label="Other categories")
    for category, color in SHOWN.items():
        group = result[result["category"] == category]
        axes.scatter(group["volatility"], group["yearly_return"], color=color, s=40, label=category)
    axes.set_title("Funds of the same category tend to sit together", loc="left")
    axes.set_xlabel("Volatility: how much the price jumps around (% a year)")
    axes.set_ylabel("Return (% a year)")
    axes.spines[["top", "right"]].set_visible(False)
    axes.grid(color="#eeeeee")
    axes.set_axisbelow(True)
    axes.legend(frameon=False, loc="center left", bbox_to_anchor=(1.01, 0.5))
    figure.tight_layout()
    figure.savefig(DATA / "features.png", dpi=130)


def main():
    funds, prices = load()
    table = price_table(prices)
    print(f"{table.shape[1]} funds on {len(table)} shared trading days")
    result = funds.merge(calculate_features(table), left_on="code", right_index=True, validate="one_to_one")
    if len(result) != len(funds) or result[FEATURES].isna().any().any():
        raise SystemExit("Some funds have missing features. Run check.py to look at the data.")
    result.to_csv(DATA / "features.csv", index=False)

    print("\nMiddle fund of each category:")
    print(result.groupby("category")[FEATURES].median().sort_values("volatility").round(2).to_string())
    print("\nHow closely the features move together (1 or -1 = the same information):")
    print(result[FEATURES].corr().round(2).to_string())
    draw(result)
    print(f"\nSaved {DATA / 'features.csv'} and features.png")


if __name__ == "__main__":
    main()
