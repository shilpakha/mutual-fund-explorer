# Lesson 3: Grouping

This is **unsupervised learning**: the model finds groups by itself, without being told the right answers.

## How K-Means works

1. Place five points at random. These are the group centres.
2. Put each fund with its nearest centre.
3. Move each centre to the average of its funds.
4. Repeat steps 2 and 3 until nothing changes.

We run this 20 times from different starting points and keep the best result, because an unlucky start can give poor groups.

## Preparing the features

- **Three features, not five.** Largest fall and worst month repeat what volatility says, so we left them out.
- **Scaled.** Every feature now has the same typical spread, so none wins because of its units.

## Choosing the number of groups

K-Means cannot tell you how many groups there are. We looked at two scores:

- **Separation** (its usual name is the silhouette score): are groups far apart from each other?
- **Steadiness:** if we leave out a fifth of the funds, do the groups stay the same?

Separation alone prefers two groups, "shares" and "not shares". That is true but not very useful. Five groups were still steady (0.96) and each one had a clear meaning. This was a judgement, so we say so openly.

## What it found

| Group | Mostly made of |
|---|---|
| Cash-like | Liquid, Arbitrage |
| Bond-like | Corporate Bond, Gilt |
| Cautious mix | Equity Savings, Balanced Advantage |
| Mostly shares, lower growth | Large Cap, Flexi Cap, ELSS, Aggressive Hybrid |
| Mostly shares, higher growth | Mid Cap, Small Cap |

Arbitrage funds buy shares, but behave like cash because each purchase is matched with an opposite trade. The model found this from prices alone.

The agreement score with the official categories is 0.36. That is not a failing mark. Five groups can never match 12 categories exactly, and the interesting part is which categories behave alike.

## The most important result

We split the five years in half and compared the order of the mostly-share funds:

| Feature | Link between the two halves |
|---|---|
| Volatility | 0.81 |
| Market link | 0.79 |
| Return | -0.16 |

A bumpy fund tended to stay bumpy. A fund with high returns did not tend to keep them. So the "higher growth" group describes the past and should not be used to choose funds.

This is also why step 4 predicts volatility and not return: there is something there to learn.

## A test we threw away

We first checked whether funds stayed in the same group in each half, and one group scored 0%. That was a fault in the test. Each half is grouped afresh, so "group 2" can mean something different each time. When a result looks strange, check the test before believing it.

## Try it yourself

1. In `groups.py`, add `"largest_fall"` and `"worst_month"` to `USED` and run it. How do the groups change?
2. Look up two of the 25 unusual funds in `data/groups.csv`. Can you find a reason, such as what the fund invests in?
3. To predict a fund's volatility next month, what is the simplest guess you could make without any model?
