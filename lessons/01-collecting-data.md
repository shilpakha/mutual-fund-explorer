# Lesson 1: Collecting data

A model learns only from the data it is given, so wrong data gives wrong answers, however good the model is.

## Words to know

- **NAV:** the price of one unit of a fund on a given day.
- **Sample:** the funds we picked, out of all the funds we could have picked.
- **Label:** a known answer for each item. Here it is the fund's official category. We will hide it from the model in step 3, then use it to judge the groups the model finds.
- **Bias:** a slant in the data that makes results misleading.

## What we did, and why

1. **Chose funds by chance.** Picking well-known or top funds would teach the model only about winners. A fixed seed (42) gives the same random choice whenever the fund list is the same.
2. **Took a similar number from each category.** Otherwise the biggest categories would dominate the groups.
3. **Used the same five years for every fund.** Comparing one fund's good year with another's bad year would be unfair.

## Three problems we found

| Problem | What it would have done | Fix |
|---|---|---|
| One category under two names | Treated similar funds as different | Merged the names |
| The same fund listed several times | Counted one fund more than once | Kept one real version |
| A 10-for-1 unit split | Made a safe fund look as if it lost 90% | Rescaled the earlier prices |

None of these caused an error message. We found them by looking at the data and asking whether it made sense.

## Try it yourself

1. Open `data/growth.png`. Which line is smoothest? Which has the deepest falls?
2. In `check.py`, change a category in `SHOWN`, for example `"Equity Savings"` to `"Gilt"`. Run it again and compare the lines.
3. Two funds can both turn 100 rupees into 170. What else would you want to know before calling them similar?

Your answer to question 3 is the start of step 2, where we turn each price history into a few numbers called **features**.
