from decimal import Decimal

from index_energia.enums import DecompRevision, NormalizedSubmarket
from index_energia.models.common import DataStatus, SdkModel


class FlowDetail(SdkModel):
    date: str
    value: Decimal | None = None
    week: int
    scenario: str
    revision: DecompRevision


class WeeklyFlowsData(SdkModel):
    recent_date: str | None = None
    flows: dict[str, list[FlowDetail]]
    data_status: DataStatus | None = None


class EnaSubmarketRow(SdkModel):
    date: str
    ena_percentualmlt: Decimal
    ena_mwmed: Decimal
    submarket: NormalizedSubmarket
    max_ena_mwmed: Decimal | None = None
    min_ena_mwmed: Decimal | None = None


class EnaSubmarketData(SdkModel):
    recent_date: str | None = None
    values: list[EnaSubmarketRow]
    data_status: DataStatus | None = None


class EnaMonthlyRow(SdkModel):
    date: str
    ena_armazenavel_regiao_mwmed: Decimal
    submarket: NormalizedSubmarket
    type: str


class EnaMonthlyData(SdkModel):
    recent_date: str | None = None
    values: list[EnaMonthlyRow]
    data_status: DataStatus | None = None


class RainForecastRow(SdkModel):
    date: str
    mm_grid: Decimal
    report_date: str
    model: str | None = None


class RainForecastDays(SdkModel):
    d0: list[RainForecastRow]
    d1: list[RainForecastRow]
    d2: list[RainForecastRow]


class RainForecastData(SdkModel):
    recent_date: str | None = None
    data: RainForecastDays
    data_status: DataStatus | None = None


class RainForecastSumRow(SdkModel):
    basin: str
    current: Decimal | None = None
    previous: Decimal | None = None


class RainForecastSumData(SdkModel):
    recent_date: str | None = None
    forecast_sums: list[RainForecastSumRow]
    data_status: DataStatus | None = None


class EnaDailyValue(SdkModel):
    date: str
    value: Decimal


class EnaWeeklyTrackingData(SdkModel):
    dates: list[str]
    ena: dict[str, list[EnaDailyValue]]
    wtd: dict[str, Decimal | str | None]
    ons: dict[str, Decimal | None]
    delta: dict[str, Decimal | str | None]
    recent_date: str | None = None
    data_status: DataStatus | None = None


class EnaTrackingValue(SdkModel):
    date: str
    current_mwmed: Decimal | None = None
    current_percentage: Decimal | None = None


class EnaTrackingGroup(SdkModel):
    label: str
    values: list[EnaTrackingValue]
    a1_mwmed: Decimal | None = None
    a2_mwmed: Decimal | None = None
    a3_mwmed: Decimal | None = None
    a1_percentage: Decimal | None = None
    a2_percentage: Decimal | None = None
    a3_percentage: Decimal | None = None


class EnaTrackingData(SdkModel):
    recent_date: str | None = None
    ena: list[EnaTrackingGroup]
    data_status: DataStatus | None = None


class MonthlyFlowForecastData(SdkModel):
    recent_date: str | None = None
    flows: dict[str, dict[str, Decimal | None]]
    data_status: DataStatus | None = None
