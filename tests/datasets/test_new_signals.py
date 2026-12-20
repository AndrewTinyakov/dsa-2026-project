import pandas as pd
import pytest

from food_inflation.datasets.agricultural_prices import producer_prices
from food_inflation.datasets.holidays import religious_holidays
from food_inflation.datasets.market_expectations import cpi_survey
from food_inflation.datasets.minimum_wage import gross_wage
from food_inflation.datasets.oil_prices import brent


def test_holiday_shares_count_days_in_each_month():
    months = pd.date_range("2023-03-01", "2023-07-01", freq="MS")
    shares = religious_holidays.monthly_shares(months)

    assert shares.loc["2023-03-01", "ramadan_share"] == pytest.approx(9 / 31)
    assert shares.loc["2023-04-01", "ramadan_share"] == pytest.approx(20 / 30)
    assert shares.loc["2023-06-01", "kurban_bayrami_share"] == pytest.approx(3 / 30)
    assert shares.loc["2023-07-01", "kurban_bayrami_share"] == pytest.approx(1 / 31)
    assert shares.loc["2023-05-01"].sum() == 0


def test_chained_index_takes_each_change_from_its_base_year():
    months = pd.date_range("2005-01-01", "2021-02-01", freq="MS")
    base_years = pd.DataFrame(index=months, columns=list(producer_prices.BASE_YEARS), dtype=float)
    base_years["2010=100"] = 1.01 ** pd.Series(range(len(months)), index=months)
    base_years["2015=100"] = 1.02 ** pd.Series(range(len(months)), index=months)
    base_years["2020=100"] = 1.03 ** pd.Series(range(len(months)), index=months)

    changes = producer_prices.chained_index(base_years).pct_change()

    assert changes.loc["2016-12-01"] == pytest.approx(0.01)
    assert changes.loc["2017-01-01"] == pytest.approx(0.02)
    assert changes.loc["2020-12-01"] == pytest.approx(0.02)
    assert changes.loc["2021-01-01"] == pytest.approx(0.03)


def test_brent_in_lira_uses_same_day_rates_only():
    days = pd.DatetimeIndex(["2024-01-02", "2024-01-03", "2024-01-04"], name="date")
    daily_brent = pd.DataFrame({"brent_usd": [80.0, 90.0, None]}, index=days)
    daily_rates = pd.DataFrame({"usd_try": [30.0, None, 31.0]}, index=days)

    monthly = brent.monthly_lira_price(daily_brent, daily_rates)

    assert monthly.loc["2024-01-01"] == pytest.approx(2400.0)


def test_expectation_is_dated_to_the_month_it_forecasts():
    survey = pd.DataFrame(
        {"expected_cpi_next_month": [1.5, 2.0]},
        index=pd.DatetimeIndex(["2023-11-01", "2023-12-01"], name="date"),
    )

    expected = cpi_survey.expectation_for_month(survey)

    assert expected.loc["2023-12-01"] == 1.5
    assert expected.loc["2024-01-01"] == 2.0


def test_minimum_wage_rise_falls_in_the_month_it_takes_effect():
    months = pd.date_range("2022-12-01", "2023-08-01", freq="MS")
    rise = gross_wage.monthly_rise(months)

    assert rise.loc["2023-01-01"] == pytest.approx((10008.00 / 6471.00 - 1) * 100)
    assert rise.loc["2023-07-01"] == pytest.approx((13414.50 / 10008.00 - 1) * 100)
    assert rise.drop([pd.Timestamp("2023-01-01"), pd.Timestamp("2023-07-01")]).eq(0).all()
