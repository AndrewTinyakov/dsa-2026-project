from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Expanding:
    def weights(self, labels: pd.DatetimeIndex) -> pd.Series:
        return pd.Series(1.0, index=labels)


@dataclass(frozen=True)
class Rolling:
    months: int

    def weights(self, labels: pd.DatetimeIndex) -> pd.Series:
        return pd.Series(1.0, index=labels[-self.months:])


@dataclass(frozen=True)
class FixedStart:
    start: pd.Timestamp

    def weights(self, labels: pd.DatetimeIndex) -> pd.Series:
        return pd.Series(1.0, index=labels[labels >= self.start])


@dataclass(frozen=True)
class ExponentialDecay:
    half_life_months: float

    def weights(self, labels: pd.DatetimeIndex) -> pd.Series:
        newest = labels.max()
        age = (newest.year - labels.year) * 12 + (newest.month - labels.month)
        return pd.Series(0.5 ** (age / self.half_life_months), index=labels)


TrainingWindow = Expanding | Rolling | FixedStart | ExponentialDecay
