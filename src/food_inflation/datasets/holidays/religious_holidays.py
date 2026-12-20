import pandas as pd
from hijridate import Gregorian, Hijri

RAMADAN_MONTH = 9
DHU_AL_HIJJAH = 12
KURBAN_FIRST_DAY = 10
KURBAN_DAYS = 4


def holiday_days(hijri_years: range) -> pd.DataFrame:
    days = []
    for year in hijri_years:
        ramadan_start = pd.Timestamp(Hijri(year, RAMADAN_MONTH, 1).to_gregorian())
        ramadan_end = pd.Timestamp(Hijri(year, RAMADAN_MONTH + 1, 1).to_gregorian())
        kurban_start = pd.Timestamp(Hijri(year, DHU_AL_HIJJAH, KURBAN_FIRST_DAY).to_gregorian())
        ramadan = pd.date_range(ramadan_start, ramadan_end, inclusive="left")
        kurban = pd.date_range(kurban_start, periods=KURBAN_DAYS)
        days.append(pd.DataFrame({"date": ramadan, "holiday": "ramadan"}))
        days.append(pd.DataFrame({"date": kurban, "holiday": "kurban_bayrami"}))
    return pd.concat(days, ignore_index=True)


def monthly_shares(months: pd.DatetimeIndex) -> pd.DataFrame:
    first_year = Gregorian.fromdate(months.min().date()).to_hijri().year - 1
    last_year = Gregorian.fromdate((months.max() + pd.offsets.MonthEnd()).date()).to_hijri().year + 1
    days = holiday_days(range(first_year, last_year + 1))
    month_of_day = days["date"].dt.to_period("M").dt.to_timestamp()
    counts = days.groupby([month_of_day, "holiday"]).size().unstack(fill_value=0).reindex(months, fill_value=0)
    return counts.div(months.days_in_month, axis=0).rename(columns=lambda name: f"{name}_share")
