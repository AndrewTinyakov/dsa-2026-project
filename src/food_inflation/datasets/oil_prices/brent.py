from datetime import date
from pathlib import Path

import pandas as pd

from .. import evds_client
from ..csv_snapshots import read_indicators

BRENT_FILE = "brent_daily.csv"
BRENT_SERIES = {"TP.BRENTPETROL.EUBP": "brent_usd"}


def download(key: str, end_date: date) -> pd.DataFrame:
    return evds_client.download_series(BRENT_FILE, BRENT_SERIES, key, end_date)


def load(raw_dir: Path) -> pd.DataFrame:
    columns = evds_client.csv_columns(BRENT_SERIES)
    return read_indicators(raw_dir / BRENT_FILE, "Tarih", "%d-%m-%Y", columns)


def monthly_lira_price(daily_brent: pd.DataFrame, daily_rates: pd.DataFrame) -> pd.Series:
    daily = daily_brent["brent_usd"] * daily_rates["usd_try"].reindex(daily_brent.index)
    return daily.dropna().resample("MS").mean().rename("brent_try")
