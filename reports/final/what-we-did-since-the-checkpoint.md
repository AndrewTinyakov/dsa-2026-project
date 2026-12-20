# What we did since the checkpoint

A study guide for the final talk. It explains every step, what we tried, what we kept, and why, in the order we did it. The [slides](BreakingBread_Final_Slides.pdf) follow the same order, and the [script](final-presentation-script.md) has the words to say.

## The idea in one minute

We want to know whether information from outside food prices can tell us next month's food inflation in Turkey. That information includes the lira, world food prices, oil, Turkish farm prices and religious holidays.

The fair way to check is to pretend we are standing at the start of each month. At that point we can use only the numbers already published, and we make a forecast. We do this for every month over many years and count how far off we were. We compare that against a forecast built only from past food prices and the calendar. If the outside data make the misses clearly smaller, the answer is yes.

They don't. The misses come from sudden jumps in vegetable and fruit prices and from lira crashes. These happen during the month itself, after any forecast has already been made.

## Where we were at the checkpoint (30 November)

- **Data:** three sources. Food CPI from TÜİK, the daily USD/TRY rate, and the FAO world food price index. 261 monthly rows, January 2005 – September 2026.
- **Test:** forecast each month of 2021–2023 (36 months), with every input two months old.
- **Result:** adding USD/TRY and FAO barely helped. RMSE fell from 4.56 to 4.49 and MAE rose from 2.98 to 3.06. Every forecast was far too low, by about 2.7 points on average.
- **Our plan:** first change how much history the model learns from. If that isn't enough, add new datasets. Keep 2024–2026 locked for a final test.

We did exactly that plan, plus a few extra checks.

## The rules we followed throughout

These are what make a "no" believable, so they are worth saying out loud.

1. **Only published data.** For each forecast month, an input is visible only once it would really have been released. Food CPI is two months behind, USD/TRY one month. A unit test changes values that weren't published yet and checks that the forecast doesn't move.
2. **A rule written before each experiment.** Before looking at results, we wrote down what would count as an improvement. That stops us from picking whichever version happened to look best.
3. **A locked test set.** January 2024 – September 2026 (33 months) was never used for any decision. We opened it once, at the end.
4. **Compare with simple averages, not just with each other.** A model is only useful if it beats easy guesses like "what this calendar month usually does".

## Step 1 · How much history to learn from (notebook 04)

**Why:** the checkpoint forecasts were too low in 2021–2023. Most training months came from 2005–2020, when inflation was much lower, so the model "expected" low inflation.

**What we tried:** six training windows:
- all history (the checkpoint design)
- the last 10 years
- the last 5 years
- the last 3 years
- everything from August 2018, when the lira crisis started
- all history, with older months counting less

**What happened:**
- In 2021–2023, shorter windows helped: food-only RMSE went from 4.56 with all history to 3.98 with only the last 3 years.
- In 2018–2020 they did not help (2.24–2.29 in every window). The model with USD/TRY and FAO got worse there: 2.30 rose to 2.57 with 3 years.

**Decision:** our rule said a window must also hold up on 2018–2020, so we kept all history.

**How to say it:** "Training on recent years fixed the crisis but broke the calm years, so by our rule we didn't adopt it."

## Step 2 · Can any model beat simple averages? (notebook 05)

**Why:** before adding data, we needed to know whether our models beat anything at all.

**What we tried:** three simple benchmarks:
- **Persistence:** next month = the last known month.
- **Last-12-month mean:** the average of the last year.
- **Same-month mean:** the average of this calendar month in all earlier years. Every January looks like past Januaries.

We compared every model against them with the Diebold–Mariano test (explained in the glossary).

**What happened:**
- **No model beat all three.** The simple averages were as good as our regressions.
- **One fix passed:** using last month's USD/TRY instead of the two-month-old one, since the exchange rate is published daily and known at once. It lowered the error in both periods (p = 0.03 over 2010–2023), so we adopted it.

**Also changed:** we widened scoring from 36 months to 168 (2010–2023), so the results are not driven by one crisis.

## Step 3 · Eight new datasets (notebooks 06, 07 and 08)

**Why:** the plan said to add data if errors stayed large.

**What we added, with when each number is known:**

| Dataset | What it measures | Known for month T by | Kept? |
|---|---|---|---|
| Brent oil in lira | Fuel and transport costs | T−1 | Yes |
| Tarım-ÜFE | Prices farmers get | T−2 | Yes |
| Producer food prices | Prices food factories charge | T−2 | Yes (step 4) |
| Ramadan and Kurban Bayramı | Share of the month's days in each holiday | Known ahead | Yes |
| Tarım-GFE | Farmers' costs: fertiliser, feed, fuel | T−4 | No: starts 2015 |
| ITO Istanbul food prices | Istanbul's own food price index | T−1 | No: no gain |
| CPI expectations | What economists expect inflation to be | Known ahead | No: starts 2013 |
| Minimum wage rise | Size of each wage rise, announced ahead | Known ahead | No: no gain |

We also added **calendar months**, an input for each month of the year. They let the model learn that January is usually high and June low.

**Cleaning problems we fixed:**
- Tarım-ÜFE comes in three base years (2010, 2015, 2020), which we chained into one index.
- Brent is priced in dollars, so we converted it to lira day by day before averaging.
- Holidays move every year, so we computed them from the Hijri calendar as the share of each month's days.
- Inflation expectations are dated to the month they forecast, not the survey month.

After this, one row is still one month (261 rows), but holds 21 signals instead of 12.

**What happened (notebook 07):**
- **Each source alone:** no gain. Brent, Tarım-ÜFE and holidays each left the error about the same.
- **Calendar months:** the big win. Over 2010–2020 they cut RMSE from 2.22 to 1.94.
- **Everything together** was the best model: 2.49 over 2010–2023.

**The real test (notebook 08):** is the gain from the outside data, or just from calendar months? We built a baseline with food history and calendar months only.
- 2010–2023: all datasets 2.49 against baseline 2.75, p = 0.050. Right on the line, so not a pass.
- 2021–2023: a clear gain, p = 0.03.
- 2010–2020: no gain at all.

**Two data tweaks we tried and dropped:**
- Three-month changes instead of one-month: 2.58.
- Capping extreme months in training: 2.57.

Both were worse than 2.49.

**How to say it:** "The new data helped only when the lira was crashing. In calm years, the calendar alone was as good."

## Step 4 · Tuning, then freezing the design (notebook 09)

**What we tried:** 15 variants. Every one is recorded, including the losers:

| Variant | RMSE 2010–2023 | Outcome |
|---|---|---|
| All datasets (from step 3) | 2.49 | Starting point |
| + producer food prices | 2.39 | Kept |
| + recent-month weighting, half-life 24–72 months | 2.31–2.38 | Kept, 36 months |
| + producer prices and weighting (final) | **2.31** | **Final design** |
| + ITO Istanbul food | 2.49 | No gain |
| + CPI expectations | 2.54 | Starts 2013; worse in 2015–2020 |
| + recent 12-month average | 2.44 | Worse in 2010–2020 |
| Average with the last-12-month mean | 2.43 | Worse in 2010–2020 |

**Recent-month weighting** is our method from beyond the course. Instead of every past month counting equally, a month's weight halves every 36 months. Last year counts fully, three years ago half, six years ago a quarter. This fixes the step 1 problem (old calm years dominating) without throwing data away. Every half-life from 24 to 72 months gave similar results, so 36 isn't a lucky pick.

**An honesty point worth mentioning:** two rejected variants had smaller p-values against the baseline (0.025 and 0.047). We didn't pick them, because they were worse overall or in calm years. Picking whichever version gives the smallest p-value would make the p-value meaningless.

**Where the final design stood before the test:**
- It beat the same-month mean (p = 0.04) and the last-12-month mean (p = 0.03) over 2010–2023.
- Against the baseline without outside data, it was still not significant (p = 0.07), because the weighting helped the baseline too.

## Step 5 · The locked final test (notebook 10)

Opened once, January 2024 – September 2026, 33 months:

| Method | RMSE | Typical miss (MAE) |
|---|---|---|
| Same-month mean | **2.05** | 1.59 |
| Baseline: food history + months | 2.12 | 1.79 |
| Final model: all outside data | 2.14 | 1.79 |
| Last-12-month mean | 2.50 | 2.12 |
| Persistence | 3.26 | 2.71 |

**Why the answer is no:** our rule needed the final model to beat the baseline with p below 0.05. It got p = 0.58, and its error was actually 2% higher. The 95% interval runs from 19% better to 24% worse, so the data might help a little or hurt a little; we can't tell them apart from nothing.

**Why it went this way:** 2024–2026 were calmer years. Inflation was falling, about 2.5% a month on average. That's the kind of period where the outside data never helped in development either.

**How accurate the model is, for a general audience:**
- A typical miss is 1.8 points.
- In 6 of 10 months it is within 2 points.
- It gets the average level right (off by only −0.2 points).
- It catches the seasons, high in winter and low in summer, but misses the surprises.

**For data scientists:**
- RMSE 2.14, MAE 1.79.
- Out-of-sample R² against the baseline: −0.02.
- It explains about 17% of the month-to-month variation.
- It clearly beats persistence (p = 0.003).

## Robustness and ablation (notebook 13)

**Robustness: we tried to break the answer:**

| Check | Error cut by outside data | p |
|---|---|---|
| Main result | −2% | 0.58 |
| Absolute instead of squared errors | 0% | 0.51 |
| Forecast on the 3rd, after the newest CPI release | 3% | 0.44 |
| Three largest shocks removed | −7% | 0.66 |
| Calm years 2010–2020 | 0% | 0.52 |
| Crisis years 2021–2023 | 44% | 0.06 |

Every 95% interval includes zero. Only the crisis comes close.

**Ablation:** we removed our beyond-the-course method (recent-month weighting):
- **Development:** it helped, 2.39 → 2.31, but not significantly (p = 0.15).
- **Test:** it was slightly worse, 2.05 → 2.14.
- **The answer doesn't depend on it:** with equal weights, the outside data still fail on the test (p = 0.64).

## Why it fails: where the shocks come from (notebook 11)

**What we did:**
1. Downloaded TÜİK's ten food groups: bread, meat, fish, dairy, oils, fruit, vegetables, sugar, other food and drinks.
2. Estimated each group's weight in the basket. TÜİK publishes the weights, but EVDS doesn't carry them, so we found the weights that rebuild the food index exactly (to within 0.02 points).
3. Split each month's surprise (actual minus that month's usual level) across the groups.

**What we found:**
- Vegetables and fruit cause about half of all surprise; since 2024, vegetables alone cause 48%.
- Shocks come in three kinds:
  - **Fresh-food supply,** where one group jumps: June 2018, November 2024, February 2026.
  - **Lira crashes,** where every group jumps together: December 2021, April 2022, summer 2023.
  - **January resets,** when prices are reset at the start of the year.
- Last month's Istanbul prices explain 11% of the surprise. The same month's explain 63%.

**So:** the shocks are measurable, but only once the month is over.

**Two more ideas we checked here:**
- **Minimum wage:** rises are announced in advance, so they could have explained January jumps. Adding them didn't help (p = 0.92), probably because the model already expects every January to be high.
- **Weather:** we briefly checked frost and rain in Antalya, Mersin, Adana and İzmir, the greenhouse regions. It explained almost nothing. This was a quick check, not kept in the repository, so don't present it as a result.

## Bonus: the end-of-month nowcast (notebook 12)

**Why:** if same-month prices explain the shocks, how well can we estimate a month right after it ends?

**What:** ITO publishes Istanbul food prices on the 1st of the next month, and TÜİK publishes on the 3rd. We built a model from last month's food inflation, this month's Istanbul prices and this month's USD/TRY.

**Result:**
- 2010–2023: RMSE 1.51 against 2.59 for the food-only version, which is about two thirds less squared error (p = 0.002).
- 2024–2026: 1.67 against 1.89; better, but not significant (p = 0.23).

**Why it's future work, not the answer:** it estimates a month that has already happened, only two days before the official number. It's like calling the match score from the highlights just before the result is announced. With daily wholesale or online supermarket prices, though, you could estimate mid-month. A 2023 paper by Soybilgen, Yazgan and Kaya did exactly that for Turkish food prices.

## Glossary

| Term | Plain meaning |
|---|---|
| **pp (percentage points)** | The unit of our errors. Predicting 3% when it was 5% is a miss of 2 pp. |
| **MAE** | The average size of a miss. |
| **RMSE** | Like MAE, but big misses count extra. Our main score. |
| **Mean error (bias)** | Whether we guess too high or too low on average. Negative means too low. |
| **Walk-forward** | Refit the model every month using only data published by then, as if living through it. |
| **Publication lag (T−1, T−2)** | How many months behind a number is when we forecast month T. |
| **Baseline** | The model without outside data: food history and calendar months. The thing to beat. |
| **Same-month mean** | The average of this calendar month in all earlier years. |
| **Persistence** | "Next month equals the last month we know." |
| **Out-of-sample R²** | The share of the baseline's squared error our model removes. Above 0 means better. |
| **Diebold–Mariano test** | Compares two forecasts month by month and asks whether the difference in errors is bigger than luck. It allows for errors that run in streaks. We use the Harvey–Leybourne–Newbold small-sample version. |
| **p-value** | How likely a gain this big would be by pure luck. Below 0.05 is our pass mark. |
| **95% interval** | The range the true effect likely lies in. If it includes zero, we can't say there is any effect. |
| **Robustness check** | Re-running the test a different way to see if the answer survives. |
| **Ablation** | Removing one part of the method to see what it adds. |
| **Recent-month weighting** | Older months count less in training; a month's weight halves every 36 months. |
| **Nowcast** | Estimating the current or just-finished month, not the future. |

## If you only remember five things

1. We followed the checkpoint plan: training windows first, then new datasets, with a rule fixed before each step.
2. We tested 10 outside sources fairly: real release dates, 168 development months, and 33 locked test months.
3. The answer is **no**. On the test, the outside data didn't beat food history plus the calendar (p = 0.58). That held under every robustness check.
4. The outside data helped only during the 2021–2023 lira crisis.
5. The shocks come from vegetables, fruit and the lira during the month itself. That's why no monthly data published in advance can catch them, and why a mid-month nowcast is the natural next study.
