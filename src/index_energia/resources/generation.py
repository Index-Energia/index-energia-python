from datetime import date
from typing import Literal

from index_energia._http import HttpTransport
from index_energia.enums import (
    DailyHourlyPeriod,
    DailyMonthlyPeriod,
    GenerationAveragePowerSource,
    GenerationPowerSource,
    Submarket,
    SubmarketWithSin,
)
from index_energia.errors import UnsupportedApiVersionError
from index_energia.models.v1.generation import (
    GenerationAveragesData,
    GenerationByPeriodData,
    GenerationBySourceData,
    GenerationHourlyData,
    WeolSummaryData,
    WeolWeeklyForecastData,
)
from index_energia.response import SdkResponse

ApiVersion = Literal["v1"]


def _version_path(version: ApiVersion) -> str:
    if version != "v1":
        raise UnsupportedApiVersionError(f"Unsupported API version: {version}")
    return version


class GenerationResource:
    def __init__(self, transport: HttpTransport) -> None:
        self._transport = transport

    def average(
        self,
        *,
        power_source: GenerationPowerSource | None = None,
        version: ApiVersion = "v1",
    ) -> SdkResponse[GenerationAveragesData]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/generation",
            params={"power_source": power_source},
            data_type=GenerationAveragesData,
        )

    def hourly(
        self,
        *,
        submarket: SubmarketWithSin = SubmarketWithSin.SU,
        power_source: GenerationPowerSource = GenerationPowerSource.WIND,
        version: ApiVersion = "v1",
    ) -> SdkResponse[GenerationHourlyData]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/generation/hourly",
            params={"submarket": submarket, "power_source": power_source},
            data_type=GenerationHourlyData,
        )

    def average_by_submarket_by_period(
        self,
        *,
        submarket: SubmarketWithSin = SubmarketWithSin.SIN,
        period: DailyMonthlyPeriod = DailyMonthlyPeriod.MONTHLY,
        limit: int = 7,
        power_source: GenerationAveragePowerSource | None = None,
        version: ApiVersion = "v1",
    ) -> SdkResponse[GenerationByPeriodData]:
        if not 1 <= limit <= 1825:
            raise ValueError("limit must be between 1 and 1825")
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/generation/average-by-submarket-by-period",
            params={
                "submarket": submarket,
                "period": period,
                "limit": limit,
                "power_source": power_source,
            },
            data_type=GenerationByPeriodData,
        )

    def consolidated_by_source(
        self,
        *,
        submarket: SubmarketWithSin = SubmarketWithSin.SE,
        period: DailyHourlyPeriod = DailyHourlyPeriod.DAILY,
        limit: int = 30,
        date: date | None = None,
        version: ApiVersion = "v1",
    ) -> SdkResponse[GenerationBySourceData]:
        if not 1 <= limit <= 365:
            raise ValueError("limit must be between 1 and 365")
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/generation/consolidated-by-source",
            params={"submarket": submarket, "period": period, "limit": limit, "date": date},
            data_type=GenerationBySourceData,
        )

    def weol_weekly_forecast(
        self,
        *,
        submarket: Submarket | None = None,
        version: ApiVersion = "v1",
    ) -> SdkResponse[WeolWeeklyForecastData]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/generation/weol/weekly-forecast",
            params={"submarket": submarket},
            data_type=WeolWeeklyForecastData,
        )

    def weol_summary_forecast(
        self,
        *,
        version: ApiVersion = "v1",
    ) -> SdkResponse[WeolSummaryData]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/generation/weol/summary-forecast",
            params={},
            data_type=WeolSummaryData,
        )