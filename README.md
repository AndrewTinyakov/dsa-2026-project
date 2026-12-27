# Food inflation in Turkey

Can exchange rates, global food prices, oil prices, Turkish agricultural prices
and religious holidays help predict monthly food inflation in Turkey?

The checkpoint question covered only exchange rates and global food prices.
After the checkpoint we added the other sources and widened the question.

## Answer

**No.** On the 33 reserved months, January 2024 – September 2026, the model
with all outside datasets forecast food inflation no better than the same
model without them (RMSE 2.14 against 2.12 pp, Diebold–Mariano p = 0.58).
The plain average for the same calendar month did best (2.05 pp).

The outside data helped only in 2021–2023, when the lira was falling fast.
Most surprises come from fresh vegetables, fruit and lira crashes that happen
inside the forecast month. Same-month ITO Istanbul food prices explain about
two thirds of them, but they are published only once the month is over.

## Notebooks

| Notebook | What it does |
|---|---|
| [01 Data preparation](notebooks/01_data_understanding_and_preparation.ipynb) | Checks coverage and missing values, and aligns food CPI, daily USD/TRY and FAO to one row per month. |
| [02 Exploration and regression](notebooks/02_exploration_and_explanatory_regression.ipynb) | Describes monthly changes through 2023 and fits explanatory regressions. |
| [03 Forecast evaluation](notebooks/03_forecast_evaluation.ipynb) | The checkpoint walk-forward backtest for 2021–2023 with a two-month availability rule. |
| [04 Training windows](notebooks/04_training_window_comparison.ipynb) | Compares six training windows under a decision rule fixed in advance. |
| [05 Predictability checks](notebooks/05_predictability_checks.ipynb) | Tests every model against simple averages and adopts a one-month USD/TRY lag. |
| [06 New data sources](notebooks/06_new_data_sources.ipynb) | Checks Brent in lira, Tarım-ÜFE, Tarım-GFE and religious holiday dates. |
| [07 New signals forecast](notebooks/07_new_signals_forecast.ipynb) | Adds the new sources to the forecast one at a time and together. |
| [08 All datasets and errors](notebooks/08_all_datasets_and_errors.ipynb) | Tests all outside data against food inflation and calendar months alone, and describes the errors. |
| [09 Model improvements](notebooks/09_model_improvements.ipynb) | Records every later change tried and fixes the final design. |
| [10 Final test](notebooks/10_final_test.ipynb) | Scores the final design once on January 2024 – September 2026. |
| [11 Food inflation shocks](notebooks/11_food_inflation_shocks.ipynb) | Splits the surprises by food group and tests whether data known in advance, including minimum wage rises, explain them. |
| [12 End-of-month nowcast](notebooks/12_end_of_month_nowcast.ipynb) | Estimates a finished month from same-month ITO prices and USD/TRY, two days before TÜİK publishes. |
| [13 Robustness and ablation](notebooks/13_robustness_and_ablation.ipynb) | The main result with a 95% interval, checks that try to overturn it, and the model with and without recent-month weighting. |

## Run the project

From the repository root, with [uv](https://docs.astral.sh/uv/) installed:

```sh
uv sync --locked
uv run food-inflation-download
uv run food-inflation-prepare
uv run jupyter lab
```

In PyCharm, use the project's `.venv` as the Python interpreter and mark
`src/` as a Sources Root under **Settings → Project → Project Structure**.
Select the same interpreter for the notebook kernel.

The download command reuses the three CSVs in `data/raw/`. If either EVDS
file is missing, it needs an [EVDS API key](https://evds3.tcmb.gov.tr/).
Set `EVDS_API_KEY` in the environment, copy `.env.example` to `.env` and
fill it in, or enter the key when prompted in a terminal. The FAO download
is public. To refresh a source, move its CSV out of `data/raw/` and rerun
the download command.

The download command also fetches Brent, Tarım-ÜFE (three base years),
Tarım-GFE, domestic producer prices for food, the ITO Istanbul food index and
the CBRT market participants' CPI expectations and the ten food CPI groups
from EVDS. The preparation command reads the local CSVs and saves
`data/interim/monthly_indicators.parquet` and `data/interim/new_signals.parquet`.
The second table holds Brent in lira, the chained Tarım-ÜFE index, Tarım-GFE,
producer food prices, the ITO food index, the expected CPI change for each
month, the gross minimum wage rise in the month it takes effect, and the
share of each month's days in Ramadan and Kurban Bayramı. The `date` index uses the first
day of each month. The table keeps the CPI calendar and averages the
published USD/TRY rates within each month. Missing daily rates are left
blank during aggregation. CPI and FAO columns contain index levels.

## Project layout

```text
data/
├── raw/         Source CSV snapshots
├── interim/     Reusable monthly indicators generated from the source CSVs
└── processed/   Datasets prepared for a specific analysis or forecast
notebooks/       Numbered notebooks for data checks and analysis
src/food_inflation/
├── datasets/
│   ├── food_cpi/            Turkish food CPI and its ten food groups
│   ├── exchange_rates/      Daily USD/TRY rates and monthly averages
│   ├── global_food_prices/  FAO food price indices
│   ├── agricultural_prices/ Tarım-ÜFE and Tarım-GFE
│   ├── oil_prices/          Daily Brent and its monthly lira price
│   ├── holidays/            Ramadan and Kurban Bayramı shares by month
│   ├── manufacturing_prices/ Domestic producer prices for food products
│   ├── istanbul_prices/     ITO Istanbul food index
│   ├── market_expectations/ CBRT survey of expected monthly CPI
│   ├── minimum_wage/        Gross minimum wage rises
│   ├── evds_client.py       Shared authentication and yearly requests
│   └── csv_snapshots.py     Shared CSV parsing, validation and saving
├── monthly_dataset/        Aligns the inputs and new signals and writes Parquet
├── forecasting/            Walk-forward forecasts, training windows and shock breakdown
└── cli.py                   Download and preparation commands
tests/
├── datasets/            New signal construction checks
├── forecasting/         Training window, leakage and shock breakdown checks
├── monthly_dataset/     Monthly table checks
└── test_cli.py           Download and offline reuse checks
handout/         Course brief and template
reports/
├── proposal/    Written proposal, slides and speaking script
├── progress/    Mid-project progress report and presentation
└── final/       December report and final presentation
```

Git ignores the data files and tracks directories once they contain tracked
files. Create the report milestone folders locally as needed.

## Reports and presentations

The proposal folder has the [written proposal](reports/proposal/food-inflation-project-proposal.pdf),
[slides](reports/proposal/food-inflation-proposal.pptx), and
[speaking script](reports/proposal/proposal-script.md). Keep the report, slides,
and any figures for each presentation in its milestone folder.

The [checkpoint presentation materials](reports/progress/checkpoint-presentation-materials.md)
collect the findings, slide figures, and proposed next experiments.
The [final paper](reports/final/BreakingBread_Final_Paper.pdf) reports the forecast results,
robustness checks, and end-of-month nowcast.
The [final presentation materials](reports/final/final-presentation-materials.md)
collect the final results and the figures saved by notebooks 10–13. The
[final slides](reports/final/BreakingBread_Final_Slides.pdf) use these figures, and the
[script](reports/final/final-presentation-script.md) has the talk and likely questions.

## Checks

```sh
uv run pytest
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/01_data_understanding_and_preparation.ipynb
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/02_exploration_and_explanatory_regression.ipynb
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/03_forecast_evaluation.ipynb
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/04_training_window_comparison.ipynb
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/05_predictability_checks.ipynb
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/06_new_data_sources.ipynb
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/07_new_signals_forecast.ipynb
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/08_all_datasets_and_errors.ipynb
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/09_model_improvements.ipynb
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/10_final_test.ipynb
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/11_food_inflation_shocks.ipynb
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/12_end_of_month_nowcast.ipynb
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/13_robustness_and_ablation.ipynb
```

Rerunning notebook 10 reproduces the final test. Its design must not change.
