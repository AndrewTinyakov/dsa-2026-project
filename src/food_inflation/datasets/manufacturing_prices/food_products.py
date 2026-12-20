from datetime import date
from pathlib import Path

import pandas as pd

from .. import evds_client
from ..csv_snapshots import read_indicators

FOOD_PPI_FILE = "food_ppi.csv"
FOOD_PPI_SERIES = {"TP.YURTICIUFE.C10": "food_ppi"}


def download(key: str, end_date: date) -> pd.DataFrame:
    return evds_client.download_series(FOOD_PPI_FILE, FOOD_PPI_SERIES, key, end_date)


def load(raw_dir: Path) -> pd.DataFrame:
    columns = evds_client.csv_columns(FOOD_PPI_SERIES)
    return read_indicators(raw_dir / FOOD_PPI_FILE, "Tarih", "%Y-%m", columns)
