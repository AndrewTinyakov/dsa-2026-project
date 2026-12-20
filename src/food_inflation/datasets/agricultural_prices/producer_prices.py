from dataclasses import dataclass
from datetime import date
from functools import partial
from pathlib import Path

import pandas as pd

from .. import evds_client
from ..csv_snapshots import read_indicators


@dataclass(frozen=True)
class BaseYearSeries:
    file: str
    code: str
    first_year: int
    last_date: date | None
    used_from: str


BASE_YEARS = {
    "2010=100": BaseYearSeries("agri_ppi_2010_base.csv", "TP.TUUFE02", 2005, date(2018, 1, 31), "2005-02"),
    "2015=100": BaseYearSeries("agri_ppi_2015_base.csv", "TP.TUUFEY02", 2016, date(2023, 12, 31), "2017-01"),
    "2020=100": BaseYearSeries("agri_ppi_2020_base.csv", "TP.TARIMUFE02", 2020, None, "2021-01"),
}


def download(base_year: BaseYearSeries, key: str, end_date: date) -> pd.DataFrame:
    last = min(base_year.last_date, end_date) if base_year.last_date else end_date
    series = {base_year.code: "agri_ppi"}
    return evds_client.download_series(base_year.file, series, key, last, base_year.first_year)


def downloads() -> dict[str, evds_client.Fetch]:
    return {base_year.file: partial(download, base_year) for base_year in BASE_YEARS.values()}


def load(raw_dir: Path) -> pd.DataFrame:
    levels = {}
    for label, base_year in BASE_YEARS.items():
        columns = evds_client.csv_columns({base_year.code: "agri_ppi"})
        levels[label] = read_indicators(raw_dir / base_year.file, "Tarih", "%Y-%m", columns)["agri_ppi"]
    return pd.DataFrame(levels)


def chained_index(base_year_levels: pd.DataFrame) -> pd.Series:
    changes = base_year_levels.pct_change(fill_method=None)
    starts = [pd.Timestamp(base_year.used_from) for base_year in BASE_YEARS.values()]
    ends = [*(start - pd.DateOffset(months=1) for start in starts[1:]), changes.index.max()]
    linked = pd.concat([
        changes.loc[start:end, label] for label, start, end in zip(BASE_YEARS, starts, ends)
    ])
    first_month = linked.index.min() - pd.DateOffset(months=1)
    levels = 100 * (1 + linked).cumprod()
    return pd.concat([pd.Series([100.0], index=[first_month]), levels]).rename("agri_ppi")
