from datetime import date
from pathlib import Path

import pandas as pd

from .. import evds_client
from ..csv_snapshots import read_indicators

CPI_EXPECTATIONS_FILE = "cpi_expectations.csv"
CPI_EXPECTATIONS_SERIES = {"TP.PKAUO.S01.B.U": "expected_cpi_next_month"}
FIRST_YEAR = 2013


def download(key: str, end_date: date) -> pd.DataFrame:
    return evds_client.download_series(CPI_EXPECTATIONS_FILE, CPI_EXPECTATIONS_SERIES, key, end_date, FIRST_YEAR)


def load(raw_dir: Path) -> pd.DataFrame:
    columns = evds_client.csv_columns(CPI_EXPECTATIONS_SERIES)
    return read_indicators(raw_dir / CPI_EXPECTATIONS_FILE, "Tarih", "%Y-%m", columns)


def expectation_for_month(survey: pd.DataFrame) -> pd.Series:
    expected = survey["expected_cpi_next_month"].copy()
    expected.index = expected.index + pd.DateOffset(months=1)
    return expected.rename("expected_cpi")
