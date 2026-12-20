from datetime import date, timedelta
from pathlib import Path

from .datasets import evds_client
from .datasets.agricultural_prices import input_prices, producer_prices
from .datasets.csv_snapshots import save_csv
from .datasets.exchange_rates import usd_try
from .datasets.food_cpi import groups as food_groups
from .datasets.food_cpi import source as food_cpi
from .datasets.global_food_prices import fao
from .datasets.istanbul_prices import ito_food
from .datasets.manufacturing_prices import food_products
from .datasets.market_expectations import cpi_survey
from .datasets.oil_prices import brent
from .monthly_dataset.build import load_sources, monthly_indicators, save_monthly_indicators
from .monthly_dataset.new_signals import new_signals, save_new_signals


def download_missing_evds(project_root: Path, downloads: dict[str, evds_client.Fetch]) -> None:
    raw_dir = project_root / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    missing = {raw_dir / file: fetch for file, fetch in downloads.items() if not (raw_dir / file).is_file()}
    if not missing:
        return

    key = evds_client.get_api_key(project_root)
    end_date = date.today().replace(day=1) - timedelta(days=1)
    for path, fetch in missing.items():
        save_csv(fetch(key, end_date), path)


def download_sources(project_root: Path) -> None:
    """Fetch missing source CSVs and reuse existing files."""
    raw_dir = project_root / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    fao_path = raw_dir / fao.FAO_FILE
    if not fao_path.is_file():
        save_csv(fao.download(), fao_path)

    download_missing_evds(project_root, {
        food_cpi.FOOD_CPI_FILE: food_cpi.download,
        usd_try.USD_TRY_FILE: usd_try.download,
    })


def download_new_signals(project_root: Path) -> None:
    """Fetch missing EVDS snapshots for the signals added after the checkpoint."""
    download_missing_evds(project_root, {
        input_prices.AGRI_INPUT_FILE: input_prices.download,
        brent.BRENT_FILE: brent.download,
        food_products.FOOD_PPI_FILE: food_products.download,
        ito_food.ITO_FOOD_FILE: ito_food.download,
        cpi_survey.CPI_EXPECTATIONS_FILE: cpi_survey.download,
        food_groups.FOOD_GROUPS_FILE: food_groups.download,
        **producer_prices.downloads(),
    })


def download() -> None:
    try:
        download_sources(Path.cwd())
        download_new_signals(Path.cwd())
    except ValueError as error:
        raise SystemExit(str(error)) from error
    print("Source CSVs are available in data/raw/.")


def prepare() -> None:
    project_root = Path.cwd()
    data_dir = project_root / "data"
    try:
        sources = load_sources(data_dir / "raw")
    except FileNotFoundError as error:
        raise SystemExit("Run food-inflation-download to get the source CSVs.") from error

    monthly = monthly_indicators(*sources)
    output_path = save_monthly_indicators(monthly, data_dir / "interim")
    print(f"Saved {len(monthly)} months to {output_path.relative_to(project_root)}.")

    try:
        signals = new_signals(data_dir / "raw", monthly.index)
    except FileNotFoundError as error:
        raise SystemExit("Run food-inflation-download to get the new signal CSVs.") from error
    signals_path = save_new_signals(signals, data_dir / "interim")
    print(f"Saved new signals to {signals_path.relative_to(project_root)}.")
