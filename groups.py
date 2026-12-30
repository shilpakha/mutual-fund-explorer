"""Step 3: group funds by behaviour, then compare the groups with the official categories.

Run:  .venv\\Scripts\\python groups.py
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_samples, silhouette_score
from sklearn.preprocessing import StandardScaler

from check import load
from collect import DATA, SEED
from features import calculate_features, price_table

# Largest fall and worst month repeat what volatility says, so they are left out.
USED = ["yearly_return", "volatility", "market_link"]
# Names for the five groups, from the calmest to the bumpiest.
NAMES = ["Cash-like", "Bond-like", "Cautious mix", "Mostly shares, lower growth", "Mostly shares, higher growth"]


def scale(features):
    """Put every feature on the same scale: average 0, typical spread 1."""
    return StandardScaler().fit_transform(features)


def group(points, count):
    """Return a group number for each fund. K-Means never sees the official categories."""
    return KMeans(count, n_init=20, random_state=SEED).fit_predict(points)


def order_by(labels, values):
    """Renumber the groups so that group 0 has the lowest average value."""
    averages = pd.Series(np.asarray(values)).groupby(labels).mean().sort_values()
    return np.array([averages.index.get_loc(label) for label in labels])


def steadiness(points, count, rounds=20):
    """Group again without a fifth of the funds, many times. 1 means the groups never change."""
    full, rng = group(points, count), np.random.default_rng(SEED)
    scores = []
    for _ in range(rounds):
        some = rng.choice(len(points), int(0.8 * len(points)), replace=False)
        scores.append(adjusted_rand_score(full[some], group(points[some], count)))
    return float(np.mean(scores))


def lasting(table):
    """Compare each feature in the first and second half of the period.

    1 means the funds kept the same order, 0 means the first half says nothing about the second.
    """
    middle = len(table) // 2
    first, second = calculate_features(table.iloc[: middle + 1]), calculate_features(table.iloc[middle:])
    return first[USED].corrwith(second[USED], method="spearman")


def find_unusual(funds):
    """Funds that are not in the group where most of their category landed."""
    usual = funds.groupby("category")["group"].agg(lambda names: names.mode()[0])
    unusual = funds.assign(usual_group=funds["category"].map(usual))
    return unusual[unusual["group"] != unusual["usual_group"]].sort_values("fit", ascending=False)


def draw(table):
    figure, axes = plt.subplots(figsize=(10, 6.2))
    axes.imshow(table, cmap="Blues", vmin=0, vmax=table.to_numpy().max() * 1.25, aspect="auto")
    for row, column in np.ndindex(table.shape):
        count = table.iloc[row, column]
        if count:
            axes.text(column, row, count, ha="center", va="center", color="white" if count > 10 else "#16243a")
    axes.set_xticks(range(table.shape[1]), [name.replace(", ", ",\n") for name in table.columns])
    axes.set_yticks(range(table.shape[0]), table.index)
    axes.xaxis.tick_top()
    axes.tick_params(length=0)
    axes.spines[:].set_visible(False)
    axes.set_title("Where the funds of each official category landed", loc="left", pad=16)
    figure.tight_layout()
    figure.savefig(DATA / "groups.png", dpi=130)


def main():
    funds = pd.read_csv(DATA / "features.csv")
    points = scale(funds[USED])

    print("How many groups? Separation and steadiness are better when closer to 1.")
    for count in range(2, 9):
        separation = silhouette_score(points, group(points, count))
        print(f"  {count} groups: separation {separation:.2f}, steadiness {steadiness(points, count):.2f}")

    labels = order_by(group(points, len(NAMES)), funds["volatility"])
    funds["group"] = pd.Categorical([NAMES[label] for label in labels], NAMES, ordered=True)
    funds["fit"] = silhouette_samples(points, labels)  # near 0 = on the border between groups

    print(f"\nUsing {len(NAMES)} groups. Middle fund of each:")
    summary = funds.groupby("group", observed=True)[USED].median().round(2)
    print(summary.assign(funds=funds["group"].value_counts()).to_string())

    table = pd.crosstab(funds["category"], funds["group"])
    table = table.loc[funds.groupby("category")["volatility"].median().sort_values().index]
    print(f"\n{table.to_string()}")
    print(f"\nAgreement with the official categories: {adjusted_rand_score(funds['category'], labels):.2f}")
    print("(1 = identical, 0 = no better than chance)")

    unusual = find_unusual(funds)
    print(f"\n{len(unusual)} funds landed away from most of their category. Clearest first:")
    print(unusual[["name", "category", "group", *USED, "fit"]].round(2).to_string(index=False))

    table_of_prices = price_table(load()[1])
    share_funds = funds.loc[funds["group"].isin(NAMES[3:]), "code"]
    print("\nDo the features last? Order of the mostly-share funds, first half against second half:")
    print(lasting(table_of_prices[share_funds]).round(2).to_string())

    funds.to_csv(DATA / "groups.csv", index=False)
    draw(table)
    print(f"\nSaved {DATA / 'groups.csv'} and groups.png")


if __name__ == "__main__":
    main()
