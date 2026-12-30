# Mutual Fund Behaviour Explorer

Groups Indian mutual funds by how their prices behave, and compares those groups with the funds' official categories.

**[Open the demo](https://mutual-fund-explorer-chi.vercel.app)** or the [Streamlit version](https://mutual-fund-explorer.streamlit.app), which may take a moment to wake up.

This is a learning project. It is not investment advice.

## Plan

- [x] 1. Collect five years of daily prices
- [x] 2. Calculate features for each fund, such as return, volatility and largest fall
- [x] 3. Group similar funds and compare the groups with the official categories
- [x] 4. Predict next month's volatility, and compare the model with a simple guess
- [x] 5. Publish a demo

Each step has a short lesson in `lessons/`.

## Run it

You need Python 3.14. In PowerShell, from this folder:

```powershell
py -V:3.14 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python collect.py
.venv\Scripts\python check.py
.venv\Scripts\python features.py
.venv\Scripts\python groups.py
.venv\Scripts\python predict.py
.venv\Scripts\python export.py
.venv\Scripts\python -m pytest
```

`collect.py` takes a few minutes. If it stops, run it again the same day and it carries on where it left off.

To see the demo on your own computer, run this and open http://127.0.0.1:8700:

```powershell
python -m http.server 8700 --bind 127.0.0.1 --directory site
```

To run the Streamlit version, which shows the same results:

```powershell
.venv\Scripts\python -m pip install -r streamlit_demo/requirements.txt
.venv\Scripts\python -m streamlit run streamlit_demo/app.py
```

## What it shows

Funds were grouped by return, volatility and how closely they move with other funds, without using their official categories.

- The 12 official categories behave like about five groups. Large Cap, Flexi Cap and ELSS funds mostly land together.
- 178 of the 203 funds landed in the same group as most of their category. The other 25 are listed by `groups.py`.
- Among mostly-share funds, volatility in the first half of the period says a lot about the second half (rank correlation 0.81). Return says almost nothing (-0.16).

**Predicting next month's volatility:** the model did not beat a simple guess in the final test.

| Typical error | Choosing year | Final test |
|---|---|---|
| Same as last month | 38.3% | **33.7%** |
| Average of last 12 months | 37.4% | 34.2% |
| Linear model | **32.8%** | 35.4% |
| Random forest | 36.9% | not tested |

The model was chosen on December 2024 to November 2025, then tested once on December 2025 to November 2026. It missed a sudden market-wide rise in March 2026 by more than the simplest guess did.

These results describe one sample over one five-year period.

## Data

- Fund list and categories: [AMFI](https://www.amfiindia.com)
- Price history: [mfapi.in](https://www.mfapi.in), a free service that is not run by AMFI

The data is saved in `data/`, which is not stored in git.

Up to 17 funds are chosen at random from each of 12 categories. Only direct plans with the growth option are used, because distributor commission and payouts would change the price for reasons unrelated to the fund's own behaviour.

Unit splits are adjusted, so a 10-for-1 split does not look like a 90% loss.

Prices that mfapi.in has wrong are corrected from AMFI's records, in `CORRECTIONS` in `collect.py`. `check.py` lists odd prices to compare.

## Known limits

- Only funds that still exist are included. Funds that closed or merged are missing, and they may have done worse, so average returns here can look better than they really were. This is called survivorship bias.
- Funds need five years of history, so newer funds are missing.
- The number of groups is a choice. Five was chosen because the groups are steady and easy to explain, but the separation score alone favours two.
- The two mostly-share groups differ mainly in past return, which did not last from one half of the period to the next.
- The final test covers only 12 months, and funds tend to move together, so one unusual month can decide the result.
- Volatility is slightly high for Liquid funds, because Monday's price includes three days of interest.
- A fund's category is the one it has today. It may have been different five years ago.

## Licence

The code and lessons are under the [MIT licence](LICENSE).

It does not cover the Marcellus and Instrument Sans fonts in `site/`, which have their own licences beside them, or the fund data, which comes from the sources listed under Data.
