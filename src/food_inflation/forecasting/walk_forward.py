import numpy as np
import pandas as pd

from .models import MODELS, Regression, weighted_prediction
from .windows import TrainingWindow

CHECKPOINT_LAGS = {"food": 2, "fx": 2, "fao": 2}
HOLIDAY_FEATURES = ("ramadan_share", "kurban_bayrami_share")
KNOWN_FEATURES = (*HOLIDAY_FEATURES, "expected_cpi", "minimum_wage_rise")
BENCHMARKS = ["Persistence", "Last-12-month mean", "Same-month mean"]
MIN_TRAINING_ROWS = 24


def months_before(month: pd.Timestamp, months: int) -> pd.Timestamp:
    return month - pd.DateOffset(months=months)


def visible_levels(levels: pd.DataFrame, target: pd.Timestamp, lags: dict[str, int]) -> pd.DataFrame:
    return pd.DataFrame(
        {name: levels[name].where(levels.index <= months_before(target, lag)) for name, lag in lags.items()}
    )


def model_table(
    levels: pd.DataFrame, target: pd.Timestamp, lags: dict[str, int], change_months: dict[str, int]
) -> pd.DataFrame:
    visible = visible_levels(levels, target, lags)
    changes = {name: visible[name].pct_change(change_months.get(name, 1), fill_method=None) * 100 for name in lags}
    table = pd.DataFrame({f"{name}_lag": changes[name].shift(lag) for name, lag in lags.items()})
    for column in KNOWN_FEATURES:
        if column in levels:
            table[column] = levels[column]
    label = visible["food"].pct_change(fill_method=None) * 100
    table["recent_food_mean"] = label.shift(lags["food"]).rolling(12).mean()
    return table.assign(label=label)


def benchmark_forecasts(labelled: pd.DataFrame, current: pd.DataFrame, window: TrainingWindow) -> dict:
    food_rows = labelled.dropna(subset=["food_lag"])
    weights = window.weights(food_rows.index)
    training = food_rows.loc[weights.index]
    same_month = training.index.month == current.index[0].month
    return {
        "first label": training.index.min(),
        "last label": training.index.max(),
        "training rows": len(training),
        "Persistence": current["food_lag"].iloc[0],
        "Last-12-month mean": labelled["label"].iloc[-12:].mean(),
        "Same-month mean": np.average(training.loc[same_month, "label"], weights=weights[same_month])
        if same_month.any()
        else np.nan,
    }


def regression_forecast(
    labelled: pd.DataFrame, current: pd.DataFrame, window: TrainingWindow, regression: Regression
) -> float:
    inputs = list(regression.inputs)
    rows = labelled.dropna(subset=inputs)
    weights = window.weights(rows.index)
    if current[inputs].isna().any().any() or len(weights) < MIN_TRAINING_ROWS:
        return np.nan
    return weighted_prediction(rows.loc[weights.index], weights, regression, current)


def forecast_month(
    levels: pd.DataFrame,
    target: pd.Timestamp,
    window: TrainingWindow,
    lags: dict[str, int] = CHECKPOINT_LAGS,
    models: dict[str, Regression] = MODELS,
    change_months: dict[str, int] | None = None,
) -> dict:
    table = model_table(levels, target, lags, change_months or {})
    current = table.loc[[target]]
    labelled = table[table["label"].notna()]

    assert labelled.index.max() <= months_before(target, lags["food"]) and current["food_lag"].notna().all()

    record = {"target": target, **benchmark_forecasts(labelled, current, window)}
    for name, regression in models.items():
        record[name] = regression_forecast(labelled, current, window, regression)
    return record


def walk_forward(
    levels: pd.DataFrame,
    targets: pd.DatetimeIndex,
    window: TrainingWindow,
    lags: dict[str, int] = CHECKPOINT_LAGS,
    models: dict[str, Regression] = MODELS,
    change_months: dict[str, int] | None = None,
) -> pd.DataFrame:
    forecasts = pd.DataFrame(
        [forecast_month(levels, target, window, lags, models, change_months) for target in targets]
    ).set_index("target")
    actual = (levels["food"].pct_change(fill_method=None) * 100).loc[targets]
    forecasts.insert(0, "actual", actual)
    return forecasts
