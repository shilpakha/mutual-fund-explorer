# Lesson 2: Features

A model cannot look at a chart and see that a fund is "bumpy". It needs numbers. A **feature** is one number that describes one thing about a fund. We turned about 1,200 daily prices per fund into five features.

## The five features

| Feature | Question it answers |
|---|---|
| `yearly_return` | How fast did it grow, as a steady yearly rate? |
| `volatility` | How much does the price jump around? |
| `largest_fall` | What was the worst drop from a high point? |
| `worst_month` | How bad was the worst calendar month? |
| `market_link` | Does it move with the other funds? 1 is always, 0 is not at all |

## What we saw

These are the middle funds of four categories, rounded.

| Category | Return a year | Volatility | Largest fall | Market link |
|---|---|---|---|---|
| Liquid | 6.5% | 0.3% | almost 0% | 0.07 |
| Gilt | 5.7% | 2.7% | -3.7% | 0.29 |
| Large Cap | 10.6% | 13.3% | -17.7% | 0.95 |
| Small Cap | 14.5% | 15.9% | -24.1% | 0.91 |

Gilt funds were bumpier than Liquid funds and still returned less over these five years. Taking more risk does not guarantee more return.

## Two traps to avoid in step 3

**1. Features that repeat each other.** Volatility and largest fall have a correlation of -0.98, so they carry almost the same information. Volatility and worst month are the same. Using all three would count risk three times and drown out the other features.

**2. Features on different scales.** Largest fall runs from 0 to -31, but market link only from about -0.2 to 1. A grouping model measures distance, so the feature with bigger numbers would win just because of its units. **Scaling** puts every feature on an equal footing.

## A fault we nearly missed

One Liquid fund had a wrong price that was only 0.5% too low. Our first check looked for moves above 15%, so it passed. For a Liquid fund, though, 0.5% in a day is enormous. We now compare each move with what is normal for that fund. That idea has a name: **anomaly detection**.

The new check flagged two other prices as well. Both matched AMFI's records, so we kept them. An unusual value is a reason to look, not a reason to delete.

## Try it yourself

1. Open `data/features.png`. Which categories sit in their own area, and which overlap?
2. Open `data/features.csv` in Excel and sort by `volatility`. Are the top 10 all Small Cap and Mid Cap funds?
3. If you could keep only three of the five features, which would you choose, and why?
