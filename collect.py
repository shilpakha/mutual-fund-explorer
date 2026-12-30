"""Step 1: choose about 200 mutual funds and save five years of their daily prices.

Run:  .venv\\Scripts\\python collect.py

Fund list and categories: AMFI (portal.amfiindia.com). Price history: mfapi.in.
"""
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import pandas as pd
import requests

LIST_URL = "https://portal.amfiindia.com/spages/NAVAll.txt"
HISTORY_URL = "https://api.mfapi.in/mf/{code}"
DATA = Path(__file__).parent / "data"
YEARS = 5
FUNDS_PER_CATEGORY = 17
SEED = 42  # the same seed picks the same funds every time

# AMFI is renaming its categories, so old and new spellings both appear. Each pattern catches both.
CATEGORIES = {
    "Large Cap": r"Equity Schemes? - Large Cap Fund",
    "Mid Cap": r"Equity Schemes? - Mid Cap Fund",
    "Small Cap": r"Equity Schemes? - Small Cap Fund",
    "Flexi Cap": r"Equity Schemes? - Flexi Cap Fund",
    "ELSS": r"Equity Schemes? - ELSS",
    "Aggressive Hybrid": r"Hybrid Schemes? - Aggressive Hybrid Fund",
    "Balanced Advantage": r"Hybrid Schemes? - (Dynamic Asset Allocation|Balanced Advantage)",
    "Equity Savings": r"Hybrid Schemes? - Equity Savings",
    "Arbitrage": r"Hybrid Schemes? - Arbitrage Fund",
    "Corporate Bond": r"(Debt Scheme|Income/Debt Oriented Schemes) - Corporate Bond Fund",
    "Gilt": r"(Debt Scheme|Income/Debt Oriented Schemes) - Gilt Fund",
    "Liquid": r"(Debt Scheme|Income/Debt Oriented Schemes) - Liquid Fund",
}

# Prices that mfapi.in has wrong, replaced with the figure in AMFI's own records.
CORRECTIONS = {(148841, "2024-02-08"): 1158.1224}


def tidy_category(heading):
    """Turn an AMFI heading into one of our category names, or None if we don't use it."""
    if not heading.startswith("Open Ended"):
        return None
    for name, pattern in CATEGORIES.items():
        if re.search(r"\(\s*" + pattern, heading):
            return name
    return None


def parse_fund_list(text):
    """Return the direct-plan growth funds in our categories."""
    rows, category = [], None
    for line in text.splitlines():
        line = line.strip()
        if ";" not in line:
            if line.startswith(("Open Ended", "Close Ended", "Interval")):
                category = tidy_category(line)
            continue
        parts = [part.strip() for part in line.split(";")]
        if category is None or len(parts) != 8 or not parts[0].isdigit():
            continue
        code, isin, _, name, plan, option, _, last_date = parts
        # Direct plans have no distributor commission, and growth options pay nothing out,
        # so changes in their price show the fund's own behaviour.
        if "direct" not in plan.lower() or "growth" not in option.lower():
            continue
        if re.search(r"unclaimed|segregated|bonus", f"{name} {option}", re.I):
            continue
        if not isin.startswith("INF"):  # no ISIN means it is not an option people can invest in
            continue
        rows.append({"option": option, "code": int(code), "name": " ".join(name.split()), "category": category, "last_date": last_date})
    funds = pd.DataFrame(rows, columns=["code", "name", "category", "last_date", "option"])
    funds["last_date"] = pd.to_datetime(funds["last_date"], format="%d-%b-%Y")
    # Some funds list special versions, such as one for provident funds. Keep only the version
    # with the plainest (shortest) option name, so that no fund is counted twice.
    funds = funds.sort_values(["option", "code"], key=lambda col: col.str.len() if col.name == "option" else col)
    return funds.drop_duplicates(["name", "category"]).sort_values("code").drop(columns="option").reset_index(drop=True)


def parse_history(payload):
    """Turn one fund's price history into a table, oldest price first."""
    prices = pd.DataFrame(payload.get("data", []), columns=["date", "nav"])
    prices["date"] = pd.to_datetime(prices["date"], format="%d-%m-%Y")
    prices["nav"] = pd.to_numeric(prices["nav"], errors="coerce")
    prices = prices[prices["nav"] > 0]
    return prices.drop_duplicates("date").sort_values("date").reset_index(drop=True)


def adjust_for_splits(prices):
    """Remove unit splits. In a 10-for-1 split the price drops to a tenth, but investors get
    ten times the units and lose nothing. Earlier prices are rescaled to match later ones.
    Returns the prices and the dates of any splits."""
    ratio = prices["nav"].shift() / prices["nav"]
    size = ratio.where(ratio >= 1, 1 / ratio)  # also catches the reverse, where units are merged
    whole = size.round()
    split = (whole >= 2) & ((size / whole - 1).abs() < 0.03)
    factor = whole.where(ratio >= 1, 1 / whole).where(split, 1.0)
    later_splits = factor[::-1].cumprod()[::-1].shift(-1, fill_value=1.0)
    return prices.assign(nav=prices["nav"] / later_splits), prices.loc[split, "date"].tolist()


def get(url, tries=3):
    for attempt in range(tries):
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            return response
        except requests.RequestException:
            if attempt == tries - 1:
                raise
            time.sleep(2 * (attempt + 1))


def fetch_history(code):
    # Each download is kept for the day, so a stopped run can carry on where it left off.
    saved = DATA / "raw" / f"{date.today()}-{code}.csv"
    if saved.exists():
        return pd.read_csv(saved, parse_dates=["date"])
    try:
        history = parse_history(get(HISTORY_URL.format(code=code)).json())
    except (requests.RequestException, ValueError) as error:
        print(f"  skipped {code}: {error}")
        return None
    saved.parent.mkdir(parents=True, exist_ok=True)
    partial = saved.with_suffix(".part")
    history.to_csv(partial, index=False)
    partial.replace(saved)
    return history


def main():
    print("Downloading the fund list from AMFI...")
    response = get(LIST_URL)
    response.encoding = "utf-8"
    funds = parse_fund_list(response.text)
    latest = funds["last_date"].max()
    funds = funds[funds["last_date"] >= latest - pd.Timedelta(days=10)]  # still active
    start = latest - pd.DateOffset(years=YEARS)
    print(f"Found {len(funds)} active funds in {funds['category'].nunique()} categories.")

    # Shuffle, then take the first funds with enough history. Choosing by chance, not by
    # results, keeps us from collecting only the winners.
    chosen, prices = [], []
    funds = funds.sample(frac=1, random_state=SEED)
    with ThreadPoolExecutor(4) as pool:  # a few at a time, to be polite to a free service
        for category in CATEGORIES:
            waiting = funds[funds["category"] == category].to_dict("records")
            kept = 0
            while waiting and kept < FUNDS_PER_CATEGORY:
                need = FUNDS_PER_CATEGORY - kept
                batch, waiting = waiting[:need], waiting[need:]
                for fund, history in zip(batch, pool.map(fetch_history, [f["code"] for f in batch])):
                    if history is None or history.empty or history["date"].min() > start:
                        continue
                    history = history[(history["date"] >= start) & (history["date"] <= latest)]
                    if history.empty or history["date"].max() < latest - pd.Timedelta(days=15):
                        continue
                    for (code, day), nav in CORRECTIONS.items():
                        if code == fund["code"]:
                            history.loc[history["date"] == day, "nav"] = nav
                    history, splits = adjust_for_splits(history)
                    for day in splits:
                        print(f"  adjusted a unit split: {fund['name']}, {day:%d %b %Y}")
                    chosen.append({key: fund[key] for key in ("code", "name", "category")})
                    prices.append(history.assign(code=fund["code"]))
                    kept += 1
            print(f"  {category}: {kept} funds")

    if not chosen:
        raise SystemExit("No prices were collected. Check your internet connection and try again.")
    pd.DataFrame(chosen).to_csv(DATA / "funds.csv", index=False)
    table = pd.concat(prices)[["code", "date", "nav"]]
    table.to_csv(DATA / "prices.csv", index=False)
    print(f"Saved {len(chosen)} funds and {len(table):,} prices, {table['date'].min():%d %b %Y} to {table['date'].max():%d %b %Y}.")


if __name__ == "__main__":
    main()
