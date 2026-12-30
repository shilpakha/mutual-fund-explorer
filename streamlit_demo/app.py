"""The demo as a Streamlit app. It shows the results saved by export.py.

Run:  .venv\\Scripts\\python -m streamlit run streamlit_demo/app.py
"""
import json
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

RESULTS = Path(__file__).parent.parent / "site" / "funds.json"
FEATURES = {
    "yearly_return": ("Return a year", "{:.1f}%"),
    "volatility": ("Volatility", "{:.1f}%"),
    "largest_fall": ("Largest fall", "{:.1f}%"),
    "worst_month": ("Worst month", "{:.1f}%"),
    "market_link": ("Market link", "{:.2f}"),
}
FIRST = "Nippon India Large Cap Fund"


@st.cache_data
def load(changed):  # `changed` is the file's time, so new results replace the remembered ones
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def choose(name):
    st.session_state.fund = name


def chart(funds, chosen):
    order = ["Chosen", "Same group", "Others"]
    shown = funds.assign(kind="Others")
    shown.loc[shown["group"] == chosen["group"], "kind"] = "Same group"
    shown.loc[shown["code"] == chosen["code"], "kind"] = "Chosen"
    shown["layer"] = shown["kind"].map({kind: -place for place, kind in enumerate(order)})
    kind = alt.Color("kind:N", title=None, sort=order, legend=alt.Legend(orient="top"),
                     scale=alt.Scale(domain=order, range=["#8a2f43", "#d08a9b", "#b4bdc9"]))
    return alt.Chart(shown.sort_values("layer")).mark_circle(opacity=1, stroke="white", strokeWidth=1).encode(
        x=alt.X("volatility:Q", title="Volatility (% a year)"),
        y=alt.Y("yearly_return:Q", title="Return (% a year)"),
        color=kind,
        size=alt.condition(alt.datum.kind == "Chosen", alt.value(300), alt.value(80)),
        tooltip=[alt.Tooltip("name", title="Fund"), alt.Tooltip("category", title="Category"),
                 alt.Tooltip("yearly_return", title="Return (%)", format=".1f"),
                 alt.Tooltip("volatility", title="Volatility (%)", format=".1f")],
    ).properties(height=440)


st.set_page_config(page_title="Mutual Fund Behaviour Explorer", layout="wide")
data = load(RESULTS.stat().st_mtime)
funds = pd.DataFrame(data["funds"])

st.title("Mutual Fund Behaviour Explorer")
st.write(f"Search {len(funds)} Indian mutual funds and see which ones behave alike, based on five years of prices.")
st.caption("A machine learning project by [Shilpa Khadilkar](https://shilpa-khadilkar.vercel.app). "
           "For learning only, not investment advice.")

names = funds["name"].tolist()
if "fund" not in st.session_state:
    st.session_state.fund = FIRST if FIRST in names else names[0]
st.selectbox("Find a fund", names, key="fund")
fund = funds[funds["name"] == st.session_state.fund].iloc[0]

left, right = st.columns([3, 2], gap="large")
with left:
    st.altair_chart(chart(funds, fund))
    st.caption("Each dot is one fund. Point at a dot to see its name.")
with right:
    st.subheader(fund["name"])
    st.write(f"Official category: {fund['category']}  \nGroup: **{fund['group']}**")
    usual = next(item["usual"] for item in data["categories"] if item["name"] == fund["category"])
    if usual == fund["group"]:
        st.write(f"Most {fund['category']} funds in this sample are in the same group.")
    else:
        st.write(f"This is unusual. Most {fund['category']} funds in this sample are in “{usual}”.")
    middle = data["middle"][fund["group"]]
    st.table(pd.DataFrame(
        {"This fund": [style.format(fund[key]) for key, (_, style) in FEATURES.items()],
         "Middle of group": [style.format(middle[key]) for key, (_, style) in FEATURES.items()]},
        index=[label for label, _ in FEATURES.values()]))
    st.write("**Funds that behaved most like it**")
    for code in fund["similar"]:
        other = funds[funds["code"] == code].iloc[0]
        st.button(f"{other['name']} ({other['category']})", key=f"similar-{code}", on_click=choose, args=(other["name"],))

st.header("What the model found")
st.write("The model grouped funds by yearly return, volatility and how closely they move with other funds. "
         f"It never saw their official categories. {data['unusual']} of the {len(funds)} funds landed away from "
         "most of their category.")
table = pd.crosstab(funds["category"], funds["group"])
table = table.reindex(index=[item["name"] for item in data["categories"]], columns=data["groups"], fill_value=0)
st.table(table.rename_axis(index=None, columns=None))

one, two = st.columns(2, gap="large")
with one:
    st.header("Risk lasted. Return did not.")
    st.write("The five years were split in half, and funds that hold mostly shares were ranked in each half. "
             "A score of 1 means the same order both times, and 0 means no link.")
    st.table(pd.DataFrame({"Link between halves": {FEATURES[key][0]: f"{value:.2f}" for key, value in data["lasting"].items()}}))
with two:
    st.header("Predicting volatility did not work")
    st.write("A model was trained to predict each fund's volatility for the next month. It won the year used to choose "
             "it, then lost the final test to a simple guess. Lower is better.")
    st.table(pd.DataFrame({
        "Choosing year": {score["method"]: f"{score['choosing']:.1f}%" for score in data["scores"]},
        "Final test": {score["method"]: "Not tested" if score["final"] is None else f"{score['final']:.1f}%" for score in data["scores"]},
    }))

st.header("Limits")
st.markdown("""
- Only funds that still exist are included, so returns here can look better than they really were.
- The funds are a random sample from 12 categories, with at least five years of history.
- Using five groups was a choice. Another number would draw the lines differently.
- Everything here describes the past.
""")
st.caption(f"Prices from {data['from']} to {data['to']}. Fund list from AMFI, prices from mfapi.in. "
           "This project is not connected with either.")
