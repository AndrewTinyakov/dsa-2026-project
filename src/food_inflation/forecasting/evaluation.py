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


def loss_gap(forecasts: pd.DataFrame, method: str, benchmark: str, power: int = 2) -> np.ndarray:
    errors = forecasts[[method, benchmark]].sub(forecasts["actual"], axis=0).to_numpy()
    return np.abs(errors[:, 1]) ** power - np.abs(errors[:, 0]) ** power


def corrected_standard_error(gap: np.ndarray, horizon: int) -> float:
    n = len(gap)
    centred = gap - gap.mean()
    autocovariances = [centred[lag:] @ centred[: n - lag] / n for lag in range(horizon)]
    long_run_variance = autocovariances[0] + 2 * sum(autocovariances[1:])
    correction = np.sqrt((n + 1 - 2 * horizon + horizon * (horizon - 1) / n) / n)
    return float(np.sqrt(long_run_variance / n) / correction)


def diebold_mariano(
    forecasts: pd.DataFrame, method: str, benchmark: str, horizon: int = 2, power: int = 2
) -> float:
    gap = loss_gap(forecasts, method, benchmark, power)
    statistic = gap.mean() / corrected_standard_error(gap, horizon)
    return float(1 - stats.t.cdf(statistic, len(gap) - 1))


def loss_gain_interval(
    forecasts: pd.DataFrame,
    method: str,
    benchmark: str,
    horizon: int = 2,
    power: int = 2,
    level: float = 0.95,
) -> tuple[float, float, float]:
    gap = loss_gap(forecasts, method, benchmark, power)
    margin = stats.t.ppf((1 + level) / 2, len(gap) - 1) * corrected_standard_error(gap, horizon)
    return float(gap.mean()), float(gap.mean() - margin), float(gap.mean() + margin)
