# Final presentation script

Eight minutes, hard stop, ten slides: about 45 seconds a slide. It follows [BreakingBread_Final_Slides.pdf](BreakingBread_Final_Slides.pdf). For the full background, read [what we did since the checkpoint](what-we-did-since-the-checkpoint.md).

A possible split: speaker 1 takes slides 1–4, speaker 2 slides 5–7, speaker 3 slides 8–10.

## 1 · Title (0:00–0:20)

We are Breaking Bread. Our question: can outside data predict monthly food inflation in Turkey? At the checkpoint, the exchange rate and world food prices barely helped. Today we show what we changed and the final answer, from a test on 33 months we kept locked until the end.

## 2 · Problem and roadmap (0:20–1:10)

Food inflation matters because it moves household budgets fast. It averaged 4.3% a month in 2021–23, with almost 16% in December 2021 alone, and still 2.5% a month since 2024.

We worked in five steps. First, how much past data to learn from. Second, whether we beat simple calendar guesses. Third, eight new datasets. Fourth, we froze the model. Fifth, the final test.

Our three contributions: a leak-free test of ten outside sources, a pre-specified final test, and a diagnosis of where the price shocks come from.

## 3 · Related work (1:10–1:50)

Three groups of studies. Simple forecasts are hard to beat: Stock and Watson showed this for US inflation, though Akdoğan and colleagues beat a naive guess for Turkish headline inflation. The lira and world prices reach Turkish shelves, as Kara and Öğünç and Furceri and colleagues show. And fresh daily prices track the current month: Soybilgen and colleagues did this for Turkish food, and found the exchange rate doesn't help.

We add a food-only test with strict publication delays and a locked test. Like earlier work, we beat a naive "same as last month" guess, but not simple calendar averages.

## 4 · Steps 1 and 2 (1:50–2:40)

At the checkpoint our forecasts were too low in the crisis, because most training years were calm. So we first tried learning only from recent years. The last three years cut the crisis error from 4.56 to 3.98. But in calm years it was no better, so we kept all history. A fix that only works in a crisis isn't reliable.

Then we used last month's exchange rate instead of a two-month-old one. That passed our test, p = 0.03, and cut the error from 2.89 to 2.69.

## 5 · Data (2:40–3:30)

Next we added eight datasets: oil in lira, two farm price indices, factory food prices, Ramadan and Kurban days, Istanbul food prices, inflation expectations and the minimum wage. Each tag shows how late that number is published, and the model only uses it from then.

One row is one month, 261 months with no missing values. We fixed 2,470 missing daily exchange rates by averaging the published days, and joined farm prices from three base years. To check for leakage, we scrambled all unpublished values: the forecasts did not move at all.

On their own, none of the datasets helped. Together, they helped only in the 2021–23 crisis.

## 6 · Method (3:30–4:20)

From the course we use linear regression with month effects, and RMSE to compare models. Beyond the course, we refit the model every month using only data published by then, give recent years more weight, and use the Diebold–Mariano test to tell a real improvement from luck.

Each change made past forecasts better. The final model beat the calendar average on 2010–23, p = 0.037. So we locked every choice before touching the test months, shown on the timeline at the bottom.

## 7 · Main result (4:20–5:20)

On the 33 unseen months, the outside data did not help.

In plain words: about six months in ten land within two points. The model follows the seasons but misses the spikes, like 8.2% in February 2024. Just guessing the usual value for that month works as well.

For the data scientists: RMSE 2.14 against 2.12 without outside data. Squared error goes up 2%, with a 95% interval from minus 19 to plus 24 percent, and the Diebold–Mariano p-value is 0.58. Our rule needed below 0.05, so the answer is no. It does clearly beat a naive "same as last month" guess.

## 8 · Robustness and ablation (5:20–6:10)

We tried to break our result in several ways, and every 95% interval crosses zero. The 2021–23 crisis came closest, at p = 0.06.

The ablation removes our recent-years weighting: still no gain, p = 0.64. The weighting reduced the crisis underprediction but did not help on 2024–26. Other half-lives gave the same error, and the minimum wage failed too.

## 9 · Why advance forecasts miss (6:10–7:00)

We split each month's surprise across TÜİK's food groups. Since 2024, 48% of the surprise came from vegetables, 61% with fruit.

Last month's Istanbul prices explain only 11% of the surprise. The same month's explain 63%, but they are published only after the month ends. So the jumps happen inside the month, after any forecast is made.

## 10 · Limits and future work (7:00–7:50)

Our limits: we used revised data, not the first releases; 33 test months give wide intervals; and we used linear models.

The takeaway: monthly data published in advance miss mid-month produce shocks. Even an estimate made right after the month ends, from Istanbul prices, cuts the error from 2.59 to 1.51 in development. So higher-frequency data, like daily market and online prices, is the most promising direction for anyone studying this next. Thank you.

## Likely questions

**Why not machine learning?** With 168 development months, flexible models overfit easily. The problem is that the information arrives too late, not that the model is too simple.

**Isn't "no" a failed project?** It is a tested answer. Rules were set before each step, the test was opened once, and the result held under every check. It also matches Soybilgen and colleagues' finding that the exchange rate is a poor predictor of Turkish food inflation.

**Why not keep the three-year window that cut the crisis error?** Our rule, set in advance, required it to also hold up in calm years. It did not.

**Why do the outside data help in 2021–23?** The lira lost about half its value in late 2021, and the cost pass-through showed up a month later. In calm years the seasonal pattern dominates.

**How do you know there is no leakage?** For every forecast, inputs are masked to their release dates. Scrambling all unpublished values moved the forecasts by 0.00 points, and a unit test checks this.

**What is the Diebold–Mariano test?** It compares two forecasts' errors month by month and asks whether the difference is bigger than chance, allowing for errors that run in streaks.

**Will you continue the project?** No. The future-work slide is a suggestion for whoever studies this next.

**Where are the data and code?** github.com/AndrewTinyakov/dsa-2026-project.
