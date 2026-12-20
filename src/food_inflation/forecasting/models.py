from dataclasses import dataclass

import numpy as np
import pandas as pd

FEATURES = ("food_lag", "fx_lag", "fao_lag")


@dataclass(frozen=True)
class Regression:
    inputs: tuple[str, ...]
    calendar_months: bool = False
    label_quantiles: tuple[float, float] | None = None


MODELS = {
    "OLS food": Regression(("food_lag",)),
    "OLS food + USD/TRY + FAO": Regression(FEATURES),
}
MONTH_MODELS = {
    "OLS food + months": Regression(("food_lag",), calendar_months=True),
    "OLS food + USD/TRY + FAO + months": Regression(FEATURES, calendar_months=True),
}


def calendar_month_columns(months: pd.DatetimeIndex) -> np.ndarray:
    return np.column_stack([(months.month == month).astype(float) for month in range(2, 13)])


def design_matrix(rows: pd.DataFrame, regression: Regression) -> np.ndarray:
    columns = [np.ones(len(rows)), *rows[list(regression.inputs)].to_numpy().T]
    if regression.calendar_months:
        columns.extend(calendar_month_columns(rows.index).T)
    return np.column_stack(columns)


def training_labels(training: pd.DataFrame, regression: Regression) -> np.ndarray:
    labels = training["label"]
    if regression.label_quantiles:
        low, high = labels.quantile(list(regression.label_quantiles))
        labels = labels.clip(low, high)
    return labels.to_numpy()


def weighted_prediction(
    training: pd.DataFrame, weights: pd.Series, regression: Regression, current: pd.DataFrame
) -> float:
    scale = np.sqrt(weights.to_numpy())
    coefficients, *_ = np.linalg.lstsq(
        design_matrix(training, regression) * scale[:, None],
        training_labels(training, regression) * scale,
        rcond=None,
    )
    return float(design_matrix(current, regression)[0] @ coefficients)
