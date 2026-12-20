from datetime import date
from pathlib import Path

import pandas as pd

from .. import evds_client
from ..csv_snapshots import read_indicators

ITO_FOOD_FILE = "ito_food.csv"
ITO_FOOD_SERIES = {"TP.FG.I2": "ito_food"}


def download(key: str, end_date: date) -> pd.DataFrame:
    return evds_client.download_series(ITO_FOOD_FILE, ITO_FOOD_SERIES, key, end_date)


def load(raw_dir: Path) -> pd.DataFrame:
    columns = evds_client.csv_columns(ITO_FOOD_SERIES)
    return read_indicators(raw_dir / ITO_FOOD_FILE, "Tarih", "%Y-%m", columns)
