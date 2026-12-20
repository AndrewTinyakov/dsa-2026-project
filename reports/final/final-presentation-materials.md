# Final presentation materials

## The question and the answer

**Can exchange rates, global food prices, oil prices, Turkish agricultural prices and religious holidays help predict monthly food inflation in Turkey?**

**No.** On the 33 months we held back until the end, January 2024 – September 2026, the model with all outside data was no more accurate than the same model without them. The simple average for the same calendar month was the most accurate method. [Final test](../../notebooks/10_final_test.ipynb)

## Suggested presentation order

1. **Since the checkpoint.** At the checkpoint, the forecasts for 2021–2023 missed by 4.5–4.7 pp RMSE and were far too low on average. We fixed the decision rules before each experiment and kept 2024–2026 locked until the end.
2. **What we tried.** Training windows, simple benchmarks, a one-month USD/TRY lag, five new data sources, calendar months, recent-month weighting.
3. **Development result.** The outside data helped only in 2021–2023.
4. **Final test.** The answer is no.
5. **Why.** Where the shocks come from, and why no data published in advance can see them.
6. **What would work.** Same-month prices estimate a finished month well. That is a different question, and the basis for future work.

## How each forecast works

A forecast for month $T$ is made at the start of $T$, using only data published by then:

| Input | Latest month used |
|---|---|
| Food inflation (TÜİK) | $T-2$ |
| USD/TRY, Brent in lira | $T-1$ |
| FAO food prices, Tarım-ÜFE, producer food prices | $T-2$ |
| Ramadan and Kurban Bayramı days, calendar month | $T$, known in advance |

The model is a linear regression, refitted every month on all earlier months, with each month's weight halving every 36 months of age. [Model improvements](../../notebooks/09_model_improvements.ipynb)

## Development results, 2010–2023

| Period | All datasets RMSE | Without outside data | p-value | Verdict |
|---|---:|---:|---:|---|
| 2010–2020 | 1.97 | 1.94 | 0.70 | No help |
| 2021–2023 | 3.84 | 4.64 | 0.03 | Helps |
| 2010–2023 | 2.49 | 2.75 | 0.05 | Borderline |

The outside data helped only when the lira was falling fast. The final design added producer food prices and recent-month weighting, which brought the 2010–2023 RMSE to 2.31 pp and the 2021–2023 mean error from −2.45 to −1.50 pp. [All datasets](../../notebooks/08_all_datasets_and_errors.ipynb) · [Model improvements](../../notebooks/09_model_improvements.ipynb)

## Final test, January 2024 – September 2026

| Method | RMSE (pp) | MAE (pp) | Mean error (pp) |
|---|---:|---:|---:|
| Same-month mean | **2.05** | 1.59 | −1.03 |
| No outside data | 2.12 | 1.79 | +0.23 |
| All datasets | 2.14 | 1.79 | −0.20 |
| Last-12-month mean | 2.50 | 2.12 | +0.62 |
| Persistence | 3.26 | 2.71 | +0.23 |

- **Primary test:** all datasets against no outside data, out-of-sample R² −0.02, p = 0.58. The answer is no.
- **How big the errors are:** food inflation averaged 2.5% a month. A typical miss was 1.8 pp, and 61% of months were within 2 pp. The model gets the level right (mean error −0.2 pp) but misses the shocks.
- **Why it matches development:** 2024–2026 were calm, falling-inflation years like 2010–2020, where the outside data never helped.

## Why the shocks cannot be forecast

We split each month's surprise, its distance from the usual level for that calendar month, across TÜİK's ten food groups. [Food inflation shocks](../../notebooks/11_food_inflation_shocks.ipynb)

| Group | Share of surprise, 2009–2026 | 2024–2026 |
|---|---:|---:|
| Vegetables | 35% | 48% |
| Fruit | 19% | 13% |
| Meat | 15% | 15% |
| Bread and cereals | 11% | 7% |
| Dairy and eggs | 10% | 10% |

The shocks are of three kinds: fresh food supply (June 2018, November 2024, February 2026), lira crashes that lift every group (December 2021, April 2022, July–August 2023), and January price resets.

| Data | Share of surprise explained |
|---|---:|
| USD/TRY change, previous month (already in the model) | 20% |
| ITO Istanbul food prices, previous month | 11% |
| ITO Istanbul food prices, **same month** | 63% |

Adding the minimum wage rise did not improve the forecast (p = 0.92). The shocks happen inside the forecast month, so monthly data published in advance cannot see them.

## What would work: an end-of-month nowcast

Once a month is over, ITO publishes its Istanbul food index on the 1st, two days before TÜİK. A regression on last month's food inflation, same-month ITO prices, same-month USD/TRY and calendar months gives: [End-of-month nowcast](../../notebooks/12_end_of_month_nowcast.ipynb)

| Period | Nowcast RMSE | Food-only nowcast | p-value |
|---|---:|---:|---:|
| 2010–2023 | 1.51 | 2.59 | 0.002 |
| 2024–2026 | 1.67 | 1.89 | 0.23 |

This estimates a finished month rather than predicting one, and the 2024–2026 gain is not significant. Daily data such as wholesale market or supermarket prices could make a mid-month estimate possible. That is the natural next study.

## Limits

- The data are revised snapshots, not the values first published.
- The 2024–2026 months were used for the final test. Notebooks 11 and 12 report them only as a check.
- The food group weights are estimated from the indices, because EVDS does not publish them. They reproduce food inflation to within 0.02 pp.

## Figures for slides

| Figure | Use it to show |
|---|---|
| [Final test: actual and forecast](figures/final-test-actual-and-forecast.png) | The forecast follows the seasons but misses the shocks. |
| [Final test: error by method](figures/final-test-error-by-method.png) | No method beats the same-month mean. |
| [Shock sources by food group](figures/shock-sources-by-food-group.png) | Vegetables and fruit cause most surprises. |
| [Nowcast, 2024–2026](figures/nowcast-2024-2026.png) | Same-month Istanbul prices catch more of the shocks, after the fact. |
