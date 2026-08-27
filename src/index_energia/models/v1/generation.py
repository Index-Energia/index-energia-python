from datetime import datetime
from decimal import Decimal

from index_energia.enums import NormalizedPowerSource, NormalizedSubmarket
from index_energia.models.common import DataStatus, SdkModel


class GenerationAveragesData(SdkModel):
    earliest_max_timestamp: datetime | None = None
    today_averages: dict[str, float]
    yesterday_averages: dict[str, float | None]
    week_ago_averages: dict[str, float | None]
    data_status: DataStatus | None = None


class HourlyValue(SdkModel):
    time: str
    value: float | None = None


class GenerationHourlyData(SdkModel):
    last_update: datetime | None = None
    today: list[HourlyValue]
    yesterday: list[HourlyValue]
    week_ago: list[HourlyValue]
    data_status: DataStatus | None = None


class GenerationByPeriodRow(SdkModel):
    submarket: NormalizedSubmarket
    date: str
    generation_mwmed: float | None = None


class GenerationByPeriodData(SdkModel):
    recent_date: datetime | None = None
    data: list[GenerationByPeriodRow]
    data_status: DataStatus | None = None


class GenerationBySourceRow(SdkModel):
    date: str
    power_source: NormalizedPowerSource
    value: float | None = None


class GenerationBySourceData(SdkModel):
    recent_date: datetime | None = None
    selected_date: datetime | None = None
    last_update: datetime | None = None
    data: list[GenerationBySourceRow]
    data_status: DataStatus | None = None


class WeolForecastRow(SdkModel):
    week: str
    start_date: datetime
    end_date: datetime
    submarket: NormalizedSubmarket
    average_pat_value: Decimal


class WeolWeeklyForecastData(SdkModel):
    d0: list[WeolForecastRow]
    d1: list[WeolForecastRow]
    d2: list[WeolForecastRow]
    recent_date: datetime | None = None
    data_status: DataStatus | None = None


class WeolSummaryRow(SdkModel):
    week: str
    start_date: datetime
    end_date: datetime
    s_prev: Decimal | None = None
    s_delta: Decimal | None = None
    ne_prev: Decimal | None = None
    ne_delta: Decimal | None = None
    n_prev: Decimal | None = None
    n_delta: Decimal | None = None
    sin_prev: Decimal | None = None
    sin_delta: Decimal | None = None


class WeolSummaryData(SdkModel):
    recent_date: datetime
    items: list[WeolSummaryRow]
    data_status: DataStatus | None = None
