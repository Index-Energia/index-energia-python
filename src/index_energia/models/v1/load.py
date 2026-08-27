from datetime import datetime
from decimal import Decimal
from typing import Literal, TypeAlias

from index_energia.enums import DecompRevision, NormalizedPowerSource, NormalizedSubmarket
from index_energia.models.common import DataStatus, SdkModel


class SubmarketAverages(SdkModel):
    sin: Decimal
    norte: Decimal
    nordeste: Decimal
    sudeste: Decimal
    sul: Decimal


class LoadAverageData(SdkModel):
    earliest_max_timestamp: datetime | None = None
    today_averages: SubmarketAverages
    yesterday_averages: SubmarketAverages
    week_ago_averages: SubmarketAverages
    data_status: DataStatus | None = None


class TimeValue(SdkModel):
    time: str
    value: Decimal | None = None


class LoadBySubmarketData(SdkModel):
    last_update: datetime | None = None
    today: list[TimeValue]
    yesterday: list[TimeValue]
    week_ago: list[TimeValue]
    data_status: DataStatus | None = None


class ProjectionValue(SdkModel):
    datetime: str
    value: Decimal | None = None


class LoadDessemData(SdkModel):
    last_update: str
    d0: list[ProjectionValue]
    d1: list[ProjectionValue]
    d2: list[ProjectionValue]
    data_status: DataStatus | None = None


class DatedValue(SdkModel):
    date: str
    value: Decimal | None = None


class LoadPenData(SdkModel):
    last_update: str | None = None
    pen: list[DatedValue]
    pen_1_rq: list[DatedValue]
    pen_2_rq: list[DatedValue]
    pmo_m0: list[DatedValue]
    pmo_m1: list[DatedValue]
    daily_updated: list[DatedValue]
    pmo_m0_month: str | None = None
    pmo_m1_month: str | None = None
    data_status: DataStatus | None = None


class AverageLastDaysRow(SdkModel):
    day: str
    average: Decimal
    submarket: NormalizedSubmarket


class AverageLastDaysData(SdkModel):
    last_update: str | None = None
    data: list[AverageLastDaysRow]
    data_status: DataStatus | None = None


class ProgramLoadData(SdkModel):
    programmed_load: list[DatedValue]
    verified_load: list[DatedValue]
    data_status: DataStatus | None = None


class EnergyBalanceRow(SdkModel):
    variable_name: str
    variable_value: Decimal
    date: datetime


class ProgramHourlyLoadData(ProgramLoadData):
    verified_load_energy_balance: list[EnergyBalanceRow]
    recent_date: str


class EnergyBalanceData(SdkModel):
    variables: list[EnergyBalanceRow]
    data_status: DataStatus | None = None


class ModulationRow(SdkModel):
    date: datetime
    power_source: NormalizedPowerSource
    modulation_pct: Decimal
    modulation_value: Decimal
    avg_pld: Decimal


class ModulationData(SdkModel):
    recent_date: str
    data: list[ModulationRow]
    data_status: DataStatus | None = None


class ModulationSummaryRow(SdkModel):
    date: datetime
    power_source: NormalizedPowerSource
    modulation_value: Decimal
    period: str
    quarter: str | None = None


class ModulationSummaryData(SdkModel):
    recent_date: str
    data: list[ModulationSummaryRow]
    data_status: DataStatus | None = None


class LoadAverageByPeriodRow(SdkModel):
    submarket: NormalizedSubmarket
    date: datetime
    avg_load: Decimal
    is_projected: bool


class LoadAverageByPeriodData(SdkModel):
    recent_date: datetime | None = None
    data: list[LoadAverageByPeriodRow]
    data_status: DataStatus | None = None


class HourlyMonthlyAverageRow(SdkModel):
    year: int
    month: int
    hour: int
    average_load: Decimal


class HourlyMonthlyAverageData(SdkModel):
    recent_date: datetime | None = None
    data: list[HourlyMonthlyAverageRow]
    data_status: DataStatus | None = None


class DecompDailyValue(SdkModel):
    date: str
    value: Decimal | None = None
    type: str


class DecompWeeklySubmarket(SdkModel):
    values: list[DecompDailyValue]
    avg_ons: Decimal | None = None
    avg_row: Decimal | None = None
    delta: Decimal | None = None


class DecompWeek(SdkModel):
    email_date: datetime
    week: int
    start_date: datetime
    end_date: datetime
    revision: DecompRevision


class DecompWeeklyData(SdkModel):
    data: dict["NormalizedSubmarketKey", DecompWeeklySubmarket]
    dates: list[str]
    recent_date: str | None = None
    weeks: list[DecompWeek]
    data_status: DataStatus | None = None


class DecompMonthlyRow(SdkModel):
    sin: Decimal | Literal["-"] | None = None
    sul: Decimal | Literal["-"] | None = None
    sudeste: Decimal | Literal["-"] | None = None
    nordeste: Decimal | Literal["-"] | None = None
    norte: Decimal | Literal["-"] | None = None
    type: str | None = None
    start_date: str | None = None
    end_date: str | None = None


class DecompMonthlyData(SdkModel):
    data: dict["DecompMonthlyKey", DecompMonthlyRow]
    recent_date: str | None = None
    data_status: DataStatus | None = None


NormalizedSubmarketKey: TypeAlias = Literal["sin", "sul", "sudeste", "nordeste", "norte"]
DecompMonthlyKey: TypeAlias = Literal[
    "week_1",
    "week_2",
    "week_3",
    "week_4",
    "week_5",
    "ons",
    "avg",
    "delta_ons",
    "delta_year",
]
