# Mutual Fund Behaviour Explorer

Groups Indian mutual funds by how their prices behave, and compares those groups with the funds' official categories.

This is a learning project. It is not investment advice.

## Plan

- [x] 1. Collect five years of daily prices
- [x] 2. Calculate features for each fund, such as return, volatility and largest fall
- [ ] 3. Group similar funds and compare the groups with the official categories
- [ ] 4. Predict next month's volatility, and compare the model with a simple guess
- [ ] 5. Publish a demo

## Run it

You need Python 3.14. In PowerShell, from this folder:

```powershell
py -V:3.14 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python collect.py
.venv\Scripts\python check.py
.venv\Scripts\python features.py
.venv\Scripts\python -m pytest
```

`collect.py` takes a few minutes. If it stops, run it again the same day and it carries on where it left off.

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
- Volatility is slightly high for Liquid funds, because Monday's price includes three days of interest.
- A fund's category is the one it has today. It may have been different five years ago.
