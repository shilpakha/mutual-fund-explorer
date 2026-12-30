# Lesson 5: Sharing the result

A result nobody can see or understand is not finished. The demo turns the project into something a visitor can try in a minute.

## Calculate once, show many times

The page does not run the model. `export.py` calculates everything in advance and saves it in `site/funds.json`, about 50 KB. The page only displays it.

This is called **batch prediction**. It suits results that change rarely. A server that runs the model for each visitor is called **online prediction**, and is worth its cost only when each visitor brings new data.

## Finding similar funds

For each fund we list the five closest funds, measured on the same three scaled features used for grouping. This method is called **nearest neighbours**. It often tells a visitor more than a group name does, because a fund near the edge of a group may be more like funds outside it.

## Showing results honestly

- The model that lost is on the page, with its scores.
- The limits have their own section and are not hidden in small print.
- Unusual funds are called unusual, not good or bad.
- The page says it is not investment advice.

## To update the data

Run the scripts in order: `collect.py`, `check.py`, `features.py`, `groups.py`, `predict.py`, `export.py`.

Look at the output of each one before the next. The group names, the list of findings in the README and the sentences on the page were written for these results. New data could change the groups, so check that the words still match the numbers.

## Try it yourself

1. Search for a fund you know. Is its group what you expected?
2. Find an unusual fund and look at the five funds most like it. What do they have in common?
3. Show the page to someone who does not work in finance. Note the first thing that confuses them.
