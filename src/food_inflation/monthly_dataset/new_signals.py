from pathlib import Path

import pandas as pd

from ..datasets.agricultural_prices import input_prices, producer_prices
from ..datasets.exchange_rates import usd_try
from ..datasets.holidays import religious_holidays
from ..datasets.istanbul_prices import ito_food
from ..datasets.manufacturing_prices import food_products
from ..datasets.market_expectations import cpi_survey
from ..datasets.minimum_wage import gross_wage
from ..datasets.oil_prices import brent
from .build import save_parquet

NEW_SIGNALS_FILE = "new_signals.parquet"


def new_signals(raw_dir: Path, months: pd.DatetimeIndex) -> pd.DataFrame:
    signals = pd.DataFrame(index=months)
    signals["brent_try"] = brent.monthly_lira_price(brent.load(raw_dir), usd_try.load(raw_dir))
    signals["agri_ppi"] = producer_prices.chained_index(producer_prices.load(raw_dir))
    signals["agri_input"] = input_prices.load(raw_dir)["agri_input"]
    signals["food_ppi"] = food_products.load(raw_dir)["food_ppi"]
    signals["ito_food"] = ito_food.load(raw_dir)["ito_food"]
    signals["expected_cpi"] = cpi_survey.expectation_for_month(cpi_survey.load(raw_dir))
    signals["minimum_wage_rise"] = gross_wage.monthly_rise(months)
    signals = signals.join(religious_holidays.monthly_shares(months))
    signals.index.name = "date"
    return signals


def save_new_signals(signals: pd.DataFrame, interim_dir: Path) -> Path:
    return save_parquet(signals, interim_dir / NEW_SIGNALS_FILE)
