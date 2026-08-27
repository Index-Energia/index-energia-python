from typing import Literal

from index_energia._http import HttpTransport
from index_energia.enums import (
    EnaTrackingByVariant,
    EnaVariant,
    EnaWeeklyTrackingVariant,
    MonthlyFlowForecastVariant,
    RainForecastModel,
    Submarket,
)
from index_energia.errors import UnsupportedApiVersionError
from index_energia.models.v1.hydrology import (
    EnaMonthlyData,
    EnaSubmarketData,
    EnaTrackingData,
    EnaWeeklyTrackingData,
    MonthlyFlowForecastData,
    RainForecastData,
    RainForecastSumData,
    WeeklyFlowsData,
)
from index_energia.response import SdkResponse

ApiVersion = Literal["v1"]


def _version_path(version: ApiVersion) -> str:
    if version != "v1":
        raise UnsupportedApiVersionError(f"Unsupported API version: {version}")
    return version


def _check_range(name: str, value: int, maximum: int) -> None:
    if not 1 <= value <= maximum:
        raise ValueError(f"{name} must be between 1 and {maximum}")


class HydrologyResource:
    def __init__(self, transport: HttpTransport) -> None:
        self._transport = transport

    def weekly_flows(self, *, version: ApiVersion = "v1") -> SdkResponse[WeeklyFlowsData]:
        return self._get_without_params("weekly-flows", version, WeeklyFlowsData)

    def weekly_flows_history(
        self, *, version: ApiVersion = "v1"
    ) -> SdkResponse[WeeklyFlowsData]:
        return self._get_without_params("weekly-flows-history", version, WeeklyFlowsData)

    def ena_submarket(
        self,
        *,
        submarket: Submarket,
        days: int = 7,
        variant: EnaVariant = EnaVariant.STORABLE,
        version: ApiVersion = "v1",
    ) -> SdkResponse[EnaSubmarketData]:
        _check_range("days", days, 1825)
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/hydrology/ena-submarket",
            params={"submarket": submarket, "days": days, "variant": variant},
            data_type=EnaSubmarketData,
        )

    def ena_submarket_monthly(
        self,
        *,
        submarket: Submarket,
        months: int = 7,
        version: ApiVersion = "v1",
    ) -> SdkResponse[EnaMonthlyData]:
        _check_range("months", months, 90)
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/hydrology/ena-submarket-monthly",
            params={"submarket": submarket, "months": months},
            data_type=EnaMonthlyData,
        )

    def rain_forecast(
        self,
        *,
        model: RainForecastModel | None = None,
        version: ApiVersion = "v1",
    ) -> SdkResponse[RainForecastData]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/hydrology/rain-forecast",
            params={"model": model},
            data_type=RainForecastData,
        )

    def rain_forecast_sum(
        self,
        *,
        model: RainForecastModel = RainForecastModel.ETA,
        version: ApiVersion = "v1",
    ) -> SdkResponse[RainForecastSumData]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/hydrology/rain-forecast-sum",
            params={"model": model},
            data_type=RainForecastSumData,
        )

    def ena_weekly_tracking(
        self,
        *,
        variant: EnaWeeklyTrackingVariant = EnaWeeklyTrackingVariant.ABSOLUTE,
        version: ApiVersion = "v1",
    ) -> SdkResponse[EnaWeeklyTrackingData]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/hydrology/ena-weekly-tracking",
            params={"variant": variant},
            data_type=EnaWeeklyTrackingData,
        )

    def ena_tracking_by(
        self,
        *,
        variant: EnaTrackingByVariant = EnaTrackingByVariant.BASIN,
        version: ApiVersion = "v1",
    ) -> SdkResponse[EnaTrackingData]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/hydrology/ena-tracking-by",
            params={"variant": variant},
            data_type=EnaTrackingData,
        )

    def monthly_flow_forecast(
        self,
        *,
        variant: MonthlyFlowForecastVariant = MonthlyFlowForecastVariant.PERCENTAGE_MLT,
        version: ApiVersion = "v1",
    ) -> SdkResponse[MonthlyFlowForecastData]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/hydrology/monthly-flow-forecast",
            params={"variant": variant},
            data_type=MonthlyFlowForecastData,
        )

    def _get_without_params(
        self,
        endpoint: str,
        version: ApiVersion,
        data_type: type[WeeklyFlowsData],
    ) -> SdkResponse[WeeklyFlowsData]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/hydrology/{endpoint}",
            params={},
            data_type=data_type,
        )