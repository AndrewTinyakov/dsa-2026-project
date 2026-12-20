import numpy as np
import pandas as pd
import pytest

from food_inflation.forecasting import shocks

GROUPS = ["vegetables", "meat", "bread"]
WEIGHTS = np.array([0.5, 0.3, 0.2])


def chained_levels(years: int = 3) -> pd.DataFrame:
    rng = np.random.default_rng(3)
    months = pd.date_range("2019-12-01", periods=12 * years + 1, freq="MS")
    groups = pd.DataFrame(
        100 * (1 + rng.normal(0.01, 0.03, size=(len(months), len(GROUPS)))).cumprod(axis=0),
        index=months,
        columns=GROUPS,
    )
    december = groups[groups.index.month == 12].reindex(months).ffill().shift(1).fillna(groups.iloc[0])
    total = pd.Series(100.0, index=months)
    for month in months[1:]:
        last_december = month - pd.DateOffset(months=month.month)
        total[month] = total[last_december] * (groups.loc[month] / december.loc[month]) @ WEIGHTS
    return groups.assign(total=total)


def test_yearly_weights_recover_the_basket():
    weights = shocks.yearly_weights(chained_levels(), "total", GROUPS)

    assert np.allclose(weights.to_numpy(), WEIGHTS, atol=1e-3)


def test_contributions_add_up_to_the_total_change():
    levels = chained_levels()
    weights = shocks.yearly_weights(levels, "total", GROUPS)
    total_change = levels["total"].pct_change() * 100

    parts = shocks.contributions(levels, weights)

    assert np.allclose(parts.sum(axis=1), total_change.loc[parts.index], atol=1e-3)


def test_seasonal_surprise_uses_only_earlier_years_of_the_same_month():
    months = pd.date_range("2015-01-01", periods=60, freq="MS")
    changes = pd.Series(months.year - 2014.0, index=months)

    surprise = shocks.seasonal_surprise(changes)

    assert surprise.index.min() == pd.Timestamp("2018-01-01")
    assert surprise.loc["2018-03-01"] == pytest.approx(4 - 2)
