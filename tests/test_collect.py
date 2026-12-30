import pandas as pd
import pytest

from collect import adjust_for_splits, parse_fund_list, parse_history, tidy_category

LIST = """Scheme Code;ISIN Div Payout/ ISIN Growth;ISIN Div Reinvestment;Scheme Name;Plan;Option;Net Asset Value;Date

Open Ended Schemes(Equity Schemes - Large Cap Fund)

Example Mutual Fund

1;INF1;-;Example  Large Cap Fund;Direct Plan;Growth Option;10.5;29-Dec-2026
2;INF2;-;Example Large Cap Fund;Regular Plan;Growth;10.1;29-Dec-2026
3;INF3;-;Example Large Cap Fund;Direct Plan;IDCW;9.1;29-Dec-2026
0;INF0;-;Example Large Cap Fund;Direct Plan;Provident Fund and Trust-Growth;11;29-Dec-2026
7;-;-;Example Other Large Cap Fund;Direct Plan;Growth;1000;29-Dec-2026
Open Ended Schemes(Equity Schemes - Thematic Fund)
4;INF4;-;Example Theme Fund;Direct Plan;Growth;10.5;29-Dec-2026
Close Ended Schemes(Equity Scheme - Large Cap Fund)
5;INF5;-;Closed Fund;Direct Plan;Growth;10.5;29-Dec-2026
Open Ended Schemes(Debt Scheme - Liquid Fund)
6;INF6;-;Example Liquid Fund - Unclaimed;Direct Plan;Growth;10.5;29-Dec-2026
"""


def test_old_and_new_category_names_match():
    old = tidy_category("Open Ended Schemes(Equity Scheme - Large Cap Fund)")
    new = tidy_category("Open Ended Schemes(Equity Schemes - Large Cap Fund)")
    assert old == new == "Large Cap"
    assert tidy_category("Open Ended Schemes ( Hybrid Schemes - Balanced Advantage Fund/ Dynamic Asset Allocation)") == "Balanced Advantage"


def test_similar_categories_stay_separate():
    assert tidy_category("Open Ended Schemes(Equity Scheme - Large & Mid Cap Fund)") is None
    assert tidy_category("Open Ended Schemes(Income/Debt Oriented Schemes - 10-year Constant Maturity Gilt Fund)") is None


def test_one_real_version_of_each_open_direct_growth_fund_is_kept():
    funds = parse_fund_list(LIST)
    assert funds["code"].tolist() == [1]
    assert funds.loc[0, "name"] == "Example Large Cap Fund"


def test_history_is_sorted_and_bad_prices_removed():
    history = parse_history({"data": [
        {"date": "03-12-2026", "nav": "11"}, {"date": "02-12-2026", "nav": "0"},
        {"date": "01-12-2026", "nav": "10"}, {"date": "01-12-2026", "nav": "10"}, {"date": "30-11-2026", "nav": "N.A."},
    ]})
    assert history["nav"].tolist() == [10, 11]
    assert parse_history({}).empty


def adjusted(navs):
    prices = pd.DataFrame({"date": pd.date_range("2026-01-01", periods=len(navs)), "nav": navs})
    result, splits = adjust_for_splits(prices)
    return result["nav"].tolist(), len(splits)


def test_splits_are_removed_but_real_falls_are_kept():
    assert adjusted([1000.0, 1010.0, 101.0, 102.0]) == (pytest.approx([100, 101, 101, 102]), 1)
    assert adjusted([10.0, 100.0, 50.0]) == (pytest.approx([50, 50, 50]), 2)
    assert adjusted([100.0, 70.0, 90.0]) == (pytest.approx([100, 70, 90]), 0)
