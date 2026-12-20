import numpy as np
import pandas as pd
from scipy import stats

METHODS = ["Persistence", "OLS food", "OLS food + USD/TRY + FAO"]


def scores(forecasts: pd.DataFrame, methods: list[str] = METHODS) -> pd.DataFrame:
    errors = forecasts[methods].sub(forecasts["actual"], axis=0)
    return pd.DataFrame({
        "Months": errors.count(),
        "RMSE (pp)": np.sqrt((errors ** 2).mean()),
        "MAE (pp)": errors.abs().mean(),
        "Mean error (pp)": errors.mean(),
    })


def out_of_sample_r2(forecasts: pd.DataFrame, method: str, benchmark: str) -> float:
    errors = forecasts[[method, benchmark]].sub(forecasts["actual"], axis=0)
    return float(1 - (errors[method] ** 2).sum() / (errors[benchmark] ** 2).sum())


def diebold_mariano(
    forecasts: pd.DataFrame, method: str, benchmark: str, horizon: int = 2, power: int = 2
) -> float:
    errors = forecasts[[method, benchmark]].sub(forecasts["actual"], axis=0).to_numpy()
    loss_gap = np.abs(errors[:, 1]) ** power - np.abs(errors[:, 0]) ** power
    n = len(loss_gap)
    centred = loss_gap - loss_gap.mean()
    autocovariances = [centred[lag:] @ centred[: n - lag] / n for lag in range(horizon)]
    long_run_variance = autocovariances[0] + 2 * sum(autocovariances[1:])
    correction = np.sqrt((n + 1 - 2 * horizon + horizon * (horizon - 1) / n) / n)
    statistic = loss_gap.mean() / np.sqrt(long_run_variance / n) * correction
    return float(1 - stats.t.cdf(statistic, n - 1))
