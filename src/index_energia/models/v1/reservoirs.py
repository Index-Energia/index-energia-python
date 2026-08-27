from datetime import datetime

from index_energia.enums import NormalizedSubmarket
from index_energia.models.common import DataStatus, SdkModel


class ReservoirLevel(SdkModel):
    submarket: NormalizedSubmarket
    value: float | None = None


class ReservoirSnapshot(SdkModel):
    date: datetime | None = None
    values: list[ReservoirLevel]


class ReservoirForecast(SdkModel):
    max_report_date: datetime
    min_forecast_date: datetime
    max_forecast_date: datetime
    levels_max: dict[str, float | None]
    levels_min: dict[str, float | None]


class ReservoirsOverviewData(SdkModel):
    most_recent: ReservoirSnapshot
    previous_day: ReservoirSnapshot
    one_week_ago: ReservoirSnapshot
    forecast: ReservoirForecast | None = None
    data_status: DataStatus | None = None


class ReservoirHistoryPoint(SdkModel):
    date: str
    value: float | None = None


class ReservoirsHistoryData(SdkModel):
    recent_date: str
    sudeste: list[ReservoirHistoryPoint]
    sul: list[ReservoirHistoryPoint]
    nordeste: list[ReservoirHistoryPoint]
    norte: list[ReservoirHistoryPoint]
    data_status: DataStatus | None = None


class ReservoirFullHistoryRow(SdkModel):
    submarket: NormalizedSubmarket
    date: datetime
    value: float


class ReservoirsFullHistoryData(SdkModel):
    recent_date: ReservoirHistoryPoint | None = None
    reservoirs_data: list[ReservoirFullHistoryRow]
    data_status: DataStatus | None = None


class DailyReservoirRow(SdkModel):
    date: str
    volume: float


class DailyReservoirData(SdkModel):
    recent_date: str
    values: list[DailyReservoirRow]
    data_status: DataStatus | None = None


class ReservoirEarmEnaRow(SdkModel):
    basin: str
    reservoir: str
    submarket: NormalizedSubmarket
    submarket_partition: float | None = None
    date: str
    reservoir_current_volume: float | None = None
    delta_6h: float | None = None
    delta_12h: float | None = None
    delta_18h: float | None = None
    delta_24h: float | None = None
    reservoir_d1: float | None = None
    reservoir_d2: float | None = None
    ena_d0: float | None = None
    ena_d1: float | None = None


class PartialForecast(SdkModel):
    common_timestamp: str | None = None
    forecast: dict[str, float | None]


class ReservoirsEarmEnaData(SdkModel):
    reservoirs: list[ReservoirEarmEnaRow]
    recent_date: str
    partial_forecast: PartialForecast
    data_status: DataStatus | None = None


class HourlyAnalysisExtra(SdkModel):
    max_din_instante: datetime
    days_of_analysis: int


class RankedReservoir(SdkModel):
    order: int
    reservoir: str
    value: float


class ReservoirsHourlyAnalysisData(SdkModel):
    extra: HourlyAnalysisExtra
    top_reservoirs_by_level: list[RankedReservoir]
    highest_reservoir_level_variation: list[RankedReservoir]
    highest_avg_turbine_discharge: list[RankedReservoir]
    highest_avg_daily_inflow: list[RankedReservoir]
    data_status: DataStatus | None = None


class ReservoirTrackingPoint(SdkModel):
    datetime: str
    val_vazao_afluente: float | None = None
    val_vazaodefluente: float | None = None
    val_vazaoturbinada: float | None = None
    val_vazaovertida: float | None = None


class ReservoirTrackingSeries(SdkModel):
    reservoir: str
    submarket: NormalizedSubmarket
    title: str
    points: list[ReservoirTrackingPoint]


class ReservoirsHourlyTrackingData(SdkModel):
    recent_date: str
    days: int
    page: int
    page_size: int
    total: int
    total_pages: int
    reservoirs: list[ReservoirTrackingSeries]
    data_status: DataStatus | None = None


class ReservoirSearchItem(SdkModel):
    reservoir: str
    title: str


class ReservoirSearchData(SdkModel):
    reservoirs: list[ReservoirSearchItem]
