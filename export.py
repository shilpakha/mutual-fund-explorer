"""Step 5: save the results the demo page needs. Run groups.py and predict.py first.

Run:  .venv\\Scripts\\python export.py

Only calculated results are saved, not the daily prices.
"""
import json
from pathlib import Path

import pandas as pd
from sklearn.neighbors import NearestNeighbors

from check import load
from collect import DATA
from features import FEATURES, price_table
from groups import NAMES, USED, find_unusual, lasting, scale

SITE = Path(__file__).parent / "site"
SIMILAR = 5


def similar_funds(funds):
    """For each fund, the codes of the funds closest to it on the features used for grouping."""
    points = scale(funds[USED])
    nearest = NearestNeighbors(n_neighbors=SIMILAR + 1).fit(points).kneighbors(points, return_distance=False)
    codes = funds["code"].to_numpy()
    return [[int(codes[other]) for other in row if other != own][:SIMILAR] for own, row in enumerate(nearest)]


def main():
    funds = pd.read_csv(DATA / "groups.csv")
    scores = pd.read_csv(DATA / "scores.csv")
    table = price_table(load()[1])
    usual = funds.groupby("category")["group"].agg(lambda names: names.mode()[0])
    share_funds = funds.loc[funds["group"].isin(NAMES[3:]), "code"]
    order = funds.groupby("category")["volatility"].median().sort_values().index

    result = {
        "from": f"{table.index[0]:%d %B %Y}",
        "to": f"{table.index[-1]:%d %B %Y}",
        "groups": NAMES,
        "categories": [{"name": name, "usual": usual[name]} for name in order],
        "unusual": len(find_unusual(funds)),
        "middle": funds.groupby("group")[FEATURES].median().round(2).to_dict("index"),
        "lasting": lasting(table[share_funds]).round(2).to_dict(),
        "scores": scores.astype(object).where(scores.notna(), None).to_dict("records"),
        "funds": funds[["code", "name", "category", "group", *FEATURES]].round(2)
        .assign(similar=similar_funds(funds)).sort_values("name", key=lambda names: names.str.lower()).to_dict("records"),
    }
    text = json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    (SITE / "funds.json").write_text(text, encoding="utf-8")
    print(f"Saved {len(funds)} funds to {SITE / 'funds.json'} ({len(text) // 1024} KB)")


if __name__ == "__main__":
    main()
