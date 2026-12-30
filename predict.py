"""Step 4: predict each fund's volatility next month, and compare with simple guesses.

Run:  .venv\\Scripts\\python predict.py
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from check import load
from collect import DATA, SEED
from features import price_table

HISTORY = 12  # months of history needed to make a prediction
TEST_MONTHS = 12  # the final exam: used once, after the model is chosen
CHOICE_MONTHS = 12  # the year before it: used to choose the model
INPUTS = ["last_month", "last_3_months", "last_12_months", "market_last_month", "biggest_day", "last_return"]
GUESSES = {"Same as last month": "last_month", "Average of last 12 months": "last_12_months"}
MODELS = {
    "Linear model": lambda: make_pipeline(StandardScaler(), Ridge(1.0)),
    "Random forest": lambda: RandomForestRegressor(200, min_samples_leaf=20, max_features=0.5, random_state=SEED, n_jobs=4),
}


def monthly_volatility(table):
    """Volatility of each fund in each whole month, in % a year."""
    daily = table.pct_change().iloc[1:]
    month = daily.index.to_period("M")
    result = 100 * daily.groupby(month).std() * np.sqrt(242)
    return result.iloc[1:-1]  # the first and last months are incomplete


def build_examples(table):
    """One row per fund and month: what was known at the end of the month before, and what came next.

    Everything is in logarithms, so being 10% out counts the same for a calm fund and a bumpy one.
    """
    volatility = np.log(monthly_volatility(table))
    daily = table.pct_change().iloc[1:]
    month = daily.index.to_period("M")
    biggest_day = np.log(100 * daily.abs().groupby(month).max()).reindex(volatility.index)
    month_return = 100 * np.log1p(daily).groupby(month).sum().reindex(volatility.index)
    market = pd.DataFrame({code: volatility.mean(axis=1) for code in volatility})
    known = {
        "last_month": volatility,
        "last_3_months": volatility.rolling(3).mean(),
        "last_12_months": volatility.rolling(HISTORY).mean(),
        "market_last_month": market,
        "biggest_day": biggest_day,
        "last_return": month_return,
    }
    # shift(1) moves each value forward a month, so a row holds only what was known beforehand.
    columns = {name: values.shift(1).stack() for name, values in known.items()}
    examples = pd.DataFrame({**columns, "actual": volatility.stack()}).dropna()
    examples.index.names = ["month", "code"]
    return examples.reset_index()


def forecast(examples, months, make_model):
    """Predict each month with a model trained only on the months before it."""
    predictions = []
    for month in months:
        past, now = examples[examples["month"] < month], examples[examples["month"] == month]
        model = make_model().fit(past[INPUTS], past["actual"])
        predictions.append(pd.Series(model.predict(now[INPUTS]), index=now.index))
    return pd.concat(predictions)


def typical_error(actual, predicted):
    """How far out a prediction typically is, in percent."""
    return 100 * (np.exp((actual - predicted).abs().mean()) - 1)


def score(examples, months, names):
    """Return the predictions of the named guesses and models, and the typical error of each."""
    rows = examples[examples["month"].isin(months)]
    predictions = pd.DataFrame({
        name: rows[GUESSES[name]] if name in GUESSES else forecast(examples, months, MODELS[name]) for name in names
    })
    return predictions, predictions.apply(lambda column: typical_error(rows["actual"], column))


def draw(by_month, model):
    figure, axes = plt.subplots(figsize=(10, 5.2))
    colors = {model: "#8a2f43", "Same as last month": "#16243a", "Average of last 12 months": "#8c97a8"}
    for name, color in colors.items():
        axes.plot(by_month.index.astype(str), by_month[name], color=color, linewidth=2.4 if name == model else 1.6,
                  marker="o", markersize=4, label=name)
    axes.set_title("Typical error in each month of the final test (lower is better)", loc="left")
    axes.set_ylabel("Typical error (%)")
    axes.set_ylim(0)
    axes.spines[["top", "right"]].set_visible(False)
    axes.grid(axis="y", color="#e4e4e4")
    axes.tick_params(axis="x", rotation=45)
    axes.legend(frameon=False)
    figure.tight_layout()
    figure.savefig(DATA / "prediction.png", dpi=130)


def main():
    funds, prices = load()
    examples = build_examples(price_table(prices))
    months = sorted(examples["month"].unique())
    test, choice = months[-TEST_MONTHS:], months[-TEST_MONTHS - CHOICE_MONTHS:-TEST_MONTHS]
    print(f"{len(examples):,} examples: {examples['code'].nunique()} funds, {months[0]} to {months[-1]}")

    print(f"\nChoosing a model on {choice[0]} to {choice[-1]}. Typical error:")
    _, choosing = score(examples, choice, [*GUESSES, *MODELS])
    print(choosing.round(1).to_string())
    model = choosing[list(MODELS)].idxmin()

    print(f"\nFinal test of the {model.lower()} on {test[0]} to {test[-1]}. Typical error:")
    predictions, errors = score(examples, test, [*GUESSES, model])
    print(errors.round(1).to_string())

    rows = examples.loc[predictions.index]
    by_month = pd.DataFrame({name: predictions[name].groupby(rows["month"]).apply(
        lambda column: typical_error(rows.loc[column.index, "actual"], column)) for name in predictions})
    print("\nMonths won by the model, out of", len(test))
    for name in GUESSES:
        print(f"  against '{name}': {(by_month[model] < by_month[name]).sum()}")

    category = rows["code"].map(funds.set_index("code")["category"])
    by_category = pd.DataFrame({name: predictions[name].groupby(category).apply(
        lambda column: typical_error(rows.loc[column.index, "actual"], column)) for name in predictions})
    print("\nTypical error by category:")
    print(by_category.round(1).to_string())

    rows[["code", "month"]].assign(
        actual=np.exp(rows["actual"]).round(3), predicted=np.exp(predictions[model]).round(3)).to_csv(
        DATA / "predictions.csv", index=False)
    pd.DataFrame({"choosing": choosing, "final": errors}).reindex([*GUESSES, *MODELS]).round(1).to_csv(
        DATA / "scores.csv", index_label="method")
    draw(by_month, model)
    print(f"\nSaved {DATA / 'predictions.csv'} and prediction.png")


if __name__ == "__main__":
    main()
