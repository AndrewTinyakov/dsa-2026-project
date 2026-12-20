# Final presentation materials

## The question and the answer

**Can exchange rates, global food prices, oil prices, Turkish agricultural prices and religious holidays help predict monthly food inflation in Turkey?**

**No.** On the 33 months we held back until the end, January 2024 – September 2026, the model with all outside data was no more accurate than the same model without them. The simple average for the same calendar month was the most accurate method. [Final test](../../notebooks/10_final_test.ipynb)

## Slides and script

The [slides](BreakingBread_Final_Slides.pdf) tell what changed since the checkpoint, in the order we did it: training windows, benchmarks, new datasets, tuning, then the locked test. They still cover the brief's items in order: contribution, related work, data, method, main result, robustness, ablation, then limits and future work. One extra slide explains why the forecast fails. The [script](final-presentation-script.md) times each slide and lists likely questions.

## Related work

| Theme | Study | Finding |
|---|---|---|
| Simple forecasts are hard to beat | Stock and Watson (2007), *Journal of Money, Credit and Banking* 39(s1), 3–33 | Univariate models forecast US inflation about as well as richer ones. |
| | Akdoğan et al. (2013), *Economic Modelling* 33, 312–325 | For Turkish headline CPI, richer models beat a random walk by about 30%. |
| The lira and world food prices pass through | Kara and Öğünç (2008), *Emerging Markets Finance and Trade* 44(6), 52–66 | Import-price pass-through in Turkey weakened after inflation targeting. |
| | Furceri et al. (2016), *Oxford Economic Papers* 68(3), 665–687 | Global food price shocks raise domestic inflation most in emerging economies. |
| Fresh prices help nowcast | Modugno (2013), *International Journal of Forecasting* 29(4), 664–675 | Nowcasts US inflation from daily, weekly and monthly data. |
| | Soybilgen, Yazgan and Kaya (2023), *Journal of Business Cycle Research* 19, 171–190 | Online prices nowcast Turkish food inflation; USD/TRY is a poor predictor. |
| Forecast comparison | Diebold and Mariano (1995), *Journal of Business and Economic Statistics* 13(3), 253–263; Harvey, Leybourne and Newbold (1997), *International Journal of Forecasting* 13(2), 281–291 | The test and small-sample correction used here. |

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

## Robustness and ablation

[Robustness and ablation](../../notebooks/13_robustness_and_ablation.ipynb). The error cut is the share of the baseline's squared error that the outside data remove. Intervals are two-sided 95%; p-values are one-sided Diebold–Mariano.

| Check | Error cut | 95% interval | p |
|---|---:|---:|---:|
| Main result, 2024–2026 | −2% | −24% to 19% | 0.58 |
| Absolute instead of squared error | 0% | −16% to 16% | 0.51 |
| Forecast after the newest CPI release | 3% | −35% to 41% | 0.44 |
| Three largest shocks removed | −7% | −39% to 25% | 0.66 |
| Development, 2010–2020 | 0% | −17% to 17% | 0.52 |
| Development, 2021–2023 | 44% | −12% to 99% | 0.06 |

**Ablation.** Recent-month weighting is the method beyond the course. It lowers the final model's development RMSE from 2.39 to 2.31 pp (p = 0.15), and on the test it is slightly worse, 2.14 against 2.05. With equal weights the outside data still fail on the test (p = 0.64).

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
| [Training windows](figures/training-windows.png) | Step 1: shorter windows help the crisis but not 2018–2020. |
| [Development path](figures/development-path.png) | How the development error fell at each step since the checkpoint. |
| [Food inflation and the split](figures/food-inflation-and-split.png) | The series, the 2021–2023 spike and the locked test period. |
| [Main result](figures/main-result.png) | Baseline against the final model on the test months. |
| [Robustness and ablation](figures/robustness-and-ablation.png) | Every interval includes zero. |
| [Ablation](figures/ablation.png) | Recent-month weighting with and without. |
| [Final test: actual and forecast](figures/final-test-actual-and-forecast.png) | The forecast follows the seasons but misses the shocks. |
| [Final test: error by method](figures/final-test-error-by-method.png) | No method beats the same-month mean. |
| [Shock sources by food group](figures/shock-sources-by-food-group.png) | Vegetables and fruit cause most surprises. |
| [Nowcast, 2024–2026](figures/nowcast-2024-2026.png) | Same-month Istanbul prices catch more of the shocks, after the fact. |
