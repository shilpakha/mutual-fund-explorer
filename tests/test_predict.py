import numpy as np
import pandas as pd
import pytest

from predict import INPUTS, MODELS, build_examples, forecast, typical_error


@pytest.fixture
def table():
    rng = np.random.default_rng(5)
    days = pd.bdate_range("2023-01-02", "2025-06-30")
    moves = rng.normal(0.0003, 1, (len(days), 6)) * np.linspace(0.002, 0.012, 6)
    return 100 * (1 + pd.DataFrame(moves, index=days, columns=range(1, 7))).cumprod()


def test_inputs_use_only_the_past(table):
    """Scramble the prices from March 2025 on. Nothing known before March may change."""
    changed = table.copy()
    changed.loc["2025-03-01":] *= np.random.default_rng(1).uniform(0.5, 1.5, changed.loc["2025-03-01":].shape)
    before, after = (build_examples(t).set_index(["month", "code"]) for t in (table, changed))
    march = pd.Period("2025-03", "M")
    pd.testing.assert_frame_equal(before.loc[:march, INPUTS], after.loc[:march, INPUTS])
    assert not np.allclose(before.loc[march, "actual"], after.loc[march, "actual"])


def test_forecast_does_not_see_the_month_it_predicts(table):
    examples = build_examples(table)
    month = examples["month"].unique()[-2]
    changed = examples.copy()
    changed.loc[changed["month"] >= month, "actual"] = 99.0
    make = MODELS["Linear model"]
    assert forecast(examples, [month], make).tolist() == forecast(changed, [month], make).tolist()


def test_typical_error_is_in_percent():
    actual = np.log(pd.Series([10.0, 10.0]))
    assert typical_error(actual, np.log(pd.Series([12.0, 12.0]))) == pytest.approx(20)
    assert typical_error(actual, actual) == 0
