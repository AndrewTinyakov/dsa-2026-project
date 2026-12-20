from datetime import date
from pathlib import Path

import pandas as pd

from .. import evds_client
from ..csv_snapshots import read_indicators

FOOD_GROUPS_FILE = "food_cpi_groups.csv"
FOOD_GROUP_SERIES = {
    "TP.TUKFIY2025.01": "food_cpi",
    "TP.TUKFIY2025.0111": "bread_cereals",
    "TP.TUKFIY2025.0112": "meat",
    "TP.TUKFIY2025.0113": "fish",
    "TP.TUKFIY2025.0114": "dairy_eggs",
    "TP.TUKFIY2025.0115": "oils_fats",
    "TP.TUKFIY2025.0116": "fruit",
    "TP.TUKFIY2025.0117": "vegetables",
    "TP.TUKFIY2025.0118": "sugar_sweets",
    "TP.TUKFIY2025.0119": "other_food",
    "TP.TUKFIY2025.012": "drinks",
}
GROUPS = [name for name in FOOD_GROUP_SERIES.values() if name != "food_cpi"]


def download(key: str, end_date: date) -> pd.DataFrame:
    return evds_client.download_series(FOOD_GROUPS_FILE, FOOD_GROUP_SERIES, key, end_date)


def load(raw_dir: Path) -> pd.DataFrame:
    columns = evds_client.csv_columns(FOOD_GROUP_SERIES)
    return read_indicators(raw_dir / FOOD_GROUPS_FILE, "Tarih", "%Y-%m", columns)
