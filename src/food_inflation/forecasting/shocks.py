import numpy as np
import pandas as pd
from scipy.optimize import nnls

SUM_TO_ONE_WEIGHT = 1000.0
MIN_EARLIER_YEARS = 3


def yearly_weights(levels: pd.DataFrame, total: str, groups: list[str]) -> pd.DataFrame:
    weights = {}
    for year in sorted(set(levels.index.year))[1:]:
        december = levels.loc[pd.Timestamp(year - 1, 12, 1)]
        months = levels.loc[str(year)]
        relative = (months[groups] / december[groups]).to_numpy()
        target = (months[total] / december[total]).to_numpy()
        sum_row = np.full((1, len(groups)), SUM_TO_ONE_WEIGHT)
        weights[year], _ = nnls(np.vstack([relative, sum_row]), np.r_[target, SUM_TO_ONE_WEIGHT])
    return pd.DataFrame(weights, index=groups).T


def contributions(levels: pd.DataFrame, weights: pd.DataFrame) -> pd.DataFrame:
    groups = list(weights.columns)
    previous = levels[groups].shift(1)
    december = levels.loc[levels.index.month == 12, groups].reindex(levels.index).ffill().shift(1)
    year_weights = weights.reindex(levels.index.year).set_axis(levels.index)
    shares = year_weights * previous / december
    shares = shares.div(shares.sum(axis=1), axis=0)
    return (shares * levels[groups].pct_change(fill_method=None) * 100).dropna()


def seasonal_surprise(changes: pd.DataFrame | pd.Series) -> pd.DataFrame | pd.Series:
    by_month = changes.groupby(changes.index.month)
    earlier_mean = by_month.transform(lambda month: month.expanding().mean().shift(1))
    earlier_years = by_month.cumcount()
    return (changes - earlier_mean)[earlier_years >= MIN_EARLIER_YEARS]


def surprise_shares(group_surprise: pd.DataFrame, total_surprise: pd.Series) -> pd.Series:
    centred = total_surprise - total_surprise.mean()
    covariance = group_surprise.sub(group_surprise.mean()).mul(centred, axis=0).sum()
    return covariance / (centred ** 2).sum()
