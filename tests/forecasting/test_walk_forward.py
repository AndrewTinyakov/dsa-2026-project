import numpy as np
import pandas as pd
import pytest

from food_inflation.forecasting.evaluation import diebold_mariano, loss_gain_interval
from food_inflation.forecasting.models import MODELS, MONTH_MODELS
from food_inflation.forecasting.walk_forward import forecast_month, model_table
from food_inflation.forecasting.windows import Expanding, ExponentialDecay, FixedStart, Rolling

LABELS = pd.date_range("2020-01-01", periods=6, freq="MS")


def synthetic_levels(months: int = 60) -> pd.DataFrame:
    rng = np.random.default_rng(1)
    growth = 1 + rng.normal(0.01, 0.02, size=(months, 3))
    return pd.DataFrame(
        100 * growth.cumprod(axis=0),
        index=pd.date_range("2015-01-01", periods=months, freq="MS"),
        columns=["food", "fx", "fao"],
    )


def test_rolling_keeps_latest_labels():
    assert Rolling(3).weights(LABELS).index.equals(LABELS[-3:])


def test_fixed_start_drops_earlier_labels():
    assert FixedStart(pd.Timestamp("2020-04-01")).weights(LABELS).index.equals(LABELS[3:])


def test_exponential_decay_halves_weight_per_half_life():
    weights = ExponentialDecay(2).weights(LABELS)
    assert weights.iloc[-1] == 1.0
    assert weights.iloc[-3] == pytest.approx(0.5)
    assert weights.iloc[-5] == pytest.approx(0.25)


@pytest.mark.parametrize("window", [Expanding(), Rolling(30), ExponentialDecay(12)])
def test_forecast_ignores_values_unpublished_at_origin(window):
    levels = synthetic_levels()
    target = levels.index[-6]
    altered = levels.copy()
    altered.loc[altered.index > target - pd.DateOffset(months=2)] *= 3

    models = {**MODELS, **MONTH_MODELS}
    original = forecast_month(levels, target, window, models=models)
    assert forecast_month(altered, target, window, models=models) == original


def test_one_month_lag_uses_latest_exchange_rate_only():
    levels = synthetic_levels()
    target = levels.index[-6]
    lags = {"food": 2, "fx": 1, "fao": 2}
    altered = levels.copy()
    altered.loc[target - pd.DateOffset(months=1), "fx"] *= 3

    original = forecast_month(levels, target, Expanding(), lags)
    changed = forecast_month(altered, target, Expanding(), lags)
    assert changed["OLS food + USD/TRY + FAO"] != original["OLS food + USD/TRY + FAO"]
    assert changed["OLS food"] == original["OLS food"]


def test_benchmarks_use_published_labels():
    levels = synthetic_levels()
    target = levels.index[-1]
    published = (levels["food"].pct_change() * 100).loc[: target - pd.DateOffset(months=2)]
    record = forecast_month(levels, target, Expanding())

    assert record["Last-12-month mean"] == pytest.approx(published.iloc[-12:].mean())
    assert record["Same-month mean"] == pytest.approx(published[published.index.month == target.month].mean())


def test_diebold_mariano_detects_the_more_accurate_forecast():
    rng = np.random.default_rng(2)
    actual = rng.normal(size=120)
    forecasts = pd.DataFrame({
        "actual": actual,
        "close": actual + rng.normal(scale=0.5, size=120),
        "far": actual + rng.normal(scale=2.0, size=120),
    })

    assert diebold_mariano(forecasts, "close", "far") < 0.01
    assert diebold_mariano(forecasts, "far", "close") > 0.99


def test_regression_needs_minimum_training_rows():
    levels = synthetic_levels()
    record = forecast_month(levels, levels.index[-1], FixedStart(levels.index[-10]))

    assert record["training rows"] < 24
    assert np.isnan(record["OLS food"])


def test_recent_food_mean_uses_only_published_months():
    levels = synthetic_levels()
    target = levels.index[-1]
    table = model_table(levels, target, {"food": 2, "fx": 1, "fao": 2}, {})
    published = (levels["food"].pct_change() * 100).loc[: target - pd.DateOffset(months=2)]

    assert table.loc[target, "recent_food_mean"] == pytest.approx(published.iloc[-12:].mean())


def test_loss_gain_interval_matches_the_one_sided_test():
    rng = np.random.default_rng(4)
    actual = rng.normal(size=80)
    forecasts = pd.DataFrame({
        "actual": actual,
        "close": actual + rng.normal(scale=0.8, size=80),
        "far": actual + rng.normal(scale=1.2, size=80),
    })

    gain, low, high = loss_gain_interval(forecasts, "close", "far", level=0.90)

    assert low < gain < high
    assert (low > 0) == (diebold_mariano(forecasts, "close", "far") < 0.05)
