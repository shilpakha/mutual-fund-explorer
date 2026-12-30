import json

import pandas as pd
import pytest

from export import SIMILAR, SITE, similar_funds


def test_similar_funds_are_the_closest_and_never_the_fund_itself():
    count = 12
    funds = pd.DataFrame({"code": range(100, 100 + count), "yearly_return": range(count),
                          "volatility": range(count), "market_link": range(count)})
    similar = similar_funds(funds)
    assert all(code not in others and len(others) == SIMILAR for code, others in zip(funds["code"], similar))
    assert set(similar[0]) == {101, 102, 103, 104, 105}


def test_the_demo_file_is_complete():
    if not (SITE / "funds.json").exists():
        pytest.skip("run export.py first")
    data = json.loads((SITE / "funds.json").read_text(encoding="utf-8"))
    codes = {fund["code"] for fund in data["funds"]}
    assert len(codes) == len(data["funds"])
    assert all(set(fund["similar"]) <= codes and fund["group"] in data["groups"] for fund in data["funds"])
