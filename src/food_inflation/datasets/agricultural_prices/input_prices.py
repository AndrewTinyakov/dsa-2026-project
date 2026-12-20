from datetime import date
from pathlib import Path

import pandas as pd

from .. import evds_client
from ..csv_snapshots import read_indicators

AGRI_INPUT_FILE = "agri_input_prices.csv"
AGRI_INPUT_SERIES = {"TP.TARIMGFE.GK378650484": "agri_input"}
FIRST_YEAR = 2015


def download(key: str, end_date: date) -> pd.DataFrame:
    return evds_client.download_series(AGRI_INPUT_FILE, AGRI_INPUT_SERIES, key, end_date, FIRST_YEAR)


def load(raw_dir: Path) -> pd.DataFrame:
    columns = evds_client.csv_columns(AGRI_INPUT_SERIES)
    return read_indicators(raw_dir / AGRI_INPUT_FILE, "Tarih", "%Y-%m", columns)
