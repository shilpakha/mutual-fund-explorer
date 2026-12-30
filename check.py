"""Look at the collected data before using it, and draw a first chart.

Run:  .venv\\Scripts\\python check.py
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from collect import DATA

BIG_MOVE = 0.15  # a one-day change above 15% is more likely a data fault than a real move
LONG_GAP = 12  # days without a price
SHOWN = {"Small Cap": "#8a2f43", "Large Cap": "#16243a", "Equity Savings": "#2f7d6b", "Liquid": "#b0761b"}


def load():
    funds = pd.read_csv(DATA / "funds.csv")
    prices = pd.read_csv(DATA / "prices.csv", parse_dates=["date"])
    return funds, prices


def find_problems(prices):
    """List sudden jumps and long gaps, one row each."""
    prices = prices.sort_values(["code", "date"])
    grouped = prices.groupby("code")
    checked = prices.assign(change=grouped["nav"].pct_change(), gap=grouped["date"].diff().dt.days)
    return checked[(checked["change"].abs() > BIG_MOVE) | (checked["gap"] > LONG_GAP)]


def find_blips(prices):
    """List one-day moves that are huge for that fund and undone the next day.

    A 0.5% fall is nothing for a Small Cap fund but very strange for a Liquid one,
    so each move is compared with the fund's own usual move.
    """
    prices = prices.sort_values(["code", "date"])
    change = prices.groupby("code")["nav"].pct_change()
    following = change.groupby(prices["code"]).shift(-1)
    usual = change.abs().groupby(prices["code"]).transform("median")
    undone = (change * following < 0) & ((change + following).abs() < 0.25 * change.abs())
    return prices.assign(change=change)[(change.abs() > 10 * usual) & undone]


def growth_by_category(funds, prices):
    """Value over time of 100 rupees in the middle (median) fund of each category."""
    table = prices.pivot(index="date", columns="code", values="nav").ffill().dropna()
    table = 100 * table / table.iloc[0]
    return table.T.groupby(funds.set_index("code")["category"]).median().T


def main():
    funds, prices = load()
    print(f"{len(funds)} funds, {len(prices):,} prices, {prices['date'].min():%d %b %Y} to {prices['date'].max():%d %b %Y}")
    print(funds["category"].value_counts(sort=False).to_string())

    problems = find_problems(prices).merge(funds, on="code")
    print(f"\nPossible data faults: {len(problems)}")
    if len(problems):
        print(problems[["name", "date", "nav", "change", "gap"]].to_string(index=False))

    blips = find_blips(prices).merge(funds, on="code")
    print(f"\nOne-day blips to compare with AMFI's records: {len(blips)}")
    if len(blips):
        print(blips[["code", "name", "date", "nav", "change"]].to_string(index=False))

    growth = growth_by_category(funds, prices)
    print("\nWhat 100 rupees became in the middle fund of each category:")
    print(growth.iloc[-1].sort_values(ascending=False).round(0).astype(int).to_string())

    figure, axes = plt.subplots(figsize=(10, 5.5))
    for category, color in SHOWN.items():
        axes.plot(growth.index, growth[category], color=color, linewidth=1.8)
        axes.annotate(category, (growth.index[-1], growth[category].iloc[-1]), xytext=(6, 0),
                      textcoords="offset points", color=color, va="center")
    axes.set_title("Growth of 100 rupees in the middle fund of four categories", loc="left")
    axes.set_ylabel("Value in rupees")
    axes.spines[["top", "right"]].set_visible(False)
    axes.grid(axis="y", color="#dddddd")
    axes.margins(x=0)
    figure.tight_layout()
    figure.subplots_adjust(right=0.84)
    figure.savefig(DATA / "growth.png", dpi=130)
    print(f"\nChart saved to {DATA / 'growth.png'}")


if __name__ == "__main__":
    main()
