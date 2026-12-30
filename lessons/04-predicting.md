# Lesson 4: Predicting

This is **supervised learning**: we show the model past examples with their answers, and it learns to predict the next answer. The answer here is a fund's volatility next month.

## The baseline comes first

A score means nothing until you compare it with a simple guess. We used two:

- next month will be the same as last month
- next month will be the average of the last 12 months

If a model cannot beat these, it has not earned its place.

## Testing fairly

- **Only the past.** To predict March, the model learns from February and earlier. Using later data by accident is called **leakage**, and it is one of the most common mistakes in ML. Our tests scramble future prices and check that nothing the model knew has changed.
- **Two separate years.** We used one year to choose between models and a later year for the final test. The final test is used once.

## The result

| Typical error | Choosing year | Final test |
|---|---|---|
| Same as last month | 38.3% | **33.7%** |
| Average of last 12 months | 37.4% | 34.2% |
| Linear model | **32.8%** | 35.4% |
| Random forest | 36.9% | not tested |

The linear model won the choosing year and lost the final test. If we had stopped after the first year, we would have claimed a success that was not real.

The simpler model also beat the more complex one in the choosing year. More complex is not always better.

## Why it lost

In March 2026 volatility rose across the whole market at once, from an average of 5.1% to 7.6%. Every method missed it. The model missed it by more than "same as last month" did, because it leans on the last three months, which had been calmer.

Fund prices alone gave no warning of that jump. Twelve months is also a short test, so one unusual month can decide the winner.

The model still put funds in the right order of bumpiness almost perfectly (0.95). But the simple guesses did that just as well (0.94 and 0.95), so it is not a win for the model.

## Why we did not fix it

We could try new inputs until the model won the final test. But then the final test would have helped to choose the model, and its score would no longer be honest. A new idea needs new months to be tested on.

## Try it yourself

1. Open `data/prediction.png`. In how many months does the model have the lowest error?
2. What information from outside the fund prices might have warned of March 2026?
3. Practise explaining this result in two minutes: what you tried, how you tested it, what happened and why.
