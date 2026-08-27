from collections.abc import Sequence
from typing import Literal

from index_energia._http import HttpTransport
from index_energia.enums import (
    BalanceSummaryVariant,
    DailyMonthlyPeriod,
    DecompRevision,
    EnergyBalanceVariant,
    MonthlyYearlyPeriod,
    Submarket,
    SubmarketWithSin,
)
from index_energia.errors import UnsupportedApiVersionError
from index_energia.models.v1.load import (
    AverageLastDaysData,
    DecompMonthlyData,
    DecompWeeklyData,
    EnergyBalanceData,
    HourlyMonthlyAverageData,
    LoadAverageByPeriodData,
    LoadAverageData,
    LoadBySubmarketData,
    LoadDessemData,
    LoadPenData,
    ModulationData,
    ModulationSummaryData,
    ProgramHourlyLoadData,
    ProgramLoadData,
)
from index_energia.response import SdkResponse

ApiVersion = Literal["v1"]


def _version_path(version: ApiVersion) -> str:
    if version != "v1":
        raise UnsupportedApiVersionError(f"Unsupported API version: {version}")
    return version


def _check_range(name: str, value: int, minimum: int, maximum: int) -> None:
    if not minimum <= value <= maximum:
        raise ValueError(f"{name} must be between {minimum} and {maximum}")


class DecompResource:
    def __init__(self, transport: HttpTransport) -> None:
        self._transport = transport

    def weekly_summary(
        self,
        *,
        week: int | None = None,
        revision: DecompRevision | None = None,
        version: ApiVersion = "v1",
    ) -> SdkResponse[DecompWeeklyData]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/load/decomp/weekly-summary",
            params={"week": week, "revision": revision},
            data_type=DecompWeeklyData,
        )

    def monthly_summary(
        self,
        *,
        version: ApiVersion = "v1",
    ) -> SdkResponse[DecompMonthlyData]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/load/decomp/monthly-summary",
            params={},
            data_type=DecompMonthlyData,
        )


class LoadResource:
    def __init__(self, transport: HttpTransport) -> None:
        self._transport = transport
        self.decomp = DecompResource(transport)

    def average(self, *, version: ApiVersion = "v1") -> SdkResponse[LoadAverageData]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/load/average",
            params={},
            data_type=LoadAverageData,
        )

    def by_submarket(
        self,
        submarket: SubmarketWithSin,
        *,
        version: ApiVersion = "v1",
    ) -> SdkResponse[LoadBySubmarketData]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/load/{submarket.value}",
            params={},
            data_type=LoadBySubmarketData,
        )

    def dessem_projection(
        self,
        submarket: SubmarketWithSin,
        *,
        version: ApiVersion = "v1",
    ) -> SdkResponse[LoadDessemData]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/load/dessem-projection/{submarket.value}",
            params={},
            data_type=LoadDessemData,
        )

    def pen_projection(
        self,
        submarket: SubmarketWithSin,
        *,
        mode: MonthlyYearlyPeriod = MonthlyYearlyPeriod.MONTHLY,
        version: ApiVersion = "v1",
    ) -> SdkResponse[LoadPenData]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/load/pen-projection/{submarket.value}",
            params={"mode": mode},
            data_type=LoadPenData,
        )

    def average_last_days(
        self,
        *,
        days: int,
        submarket: SubmarketWithSin | None = None,
        version: ApiVersion = "v1",
    ) -> SdkResponse[AverageLastDaysData]:
        _check_range("days", days, 1, 395)
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/load/average-last-days",
            params={"days": days, "submarket": submarket},
            data_type=AverageLastDaysData,
        )

    def program_daily(
        self,
        submarket: SubmarketWithSin,
        *,
        limit: int,
        version: ApiVersion = "v1",
    ) -> SdkResponse[ProgramLoadData]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/load/program-daily/{submarket.value}",
            params={"limit": limit},
            data_type=ProgramLoadData,
        )

    def program_hourly(
        self,
        submarket: SubmarketWithSin,
        *,
        limit: int,
        version: ApiVersion = "v1",
    ) -> SdkResponse[ProgramHourlyLoadData]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/load/program-hourly/{submarket.value}",
            params={"limit": limit},
            data_type=ProgramHourlyLoadData,
        )

    def balance(
        self,
        *,
        days: int,
        variables: Sequence[str] = (),
        variant: EnergyBalanceVariant = EnergyBalanceVariant.RAW,
        version: ApiVersion = "v1",
    ) -> SdkResponse[EnergyBalanceData]:
        _check_range("days", days, 1, 180)
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/load/balance",
            params={"days": days, "variables": list(variables), "variant": variant},
            data_type=EnergyBalanceData,
        )

    def modulation(
        self,
        *,
        submarket: Submarket,
        period: DailyMonthlyPeriod = DailyMonthlyPeriod.DAILY,
        limit: int = 30,
        version: ApiVersion = "v1",
    ) -> SdkResponse[ModulationData]:
        _check_range("limit", limit, 1, 365)
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/load/balance-submarket-by-period-analysis",
            params={"submarket": submarket, "period": period, "limit": limit},
            data_type=ModulationData,
        )

    def modulation_summary(
        self,
        *,
        submarket: Submarket,
        variant: BalanceSummaryVariant = BalanceSummaryVariant.SUMMARY,
        version: ApiVersion = "v1",
    ) -> SdkResponse[ModulationSummaryData]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/load/balance-submarket-by-period-summary-analysis",
            params={"submarket": submarket, "variant": variant},
            data_type=ModulationSummaryData,
        )

    def average_by_submarket_by_period(
        self,
        *,
        submarket: SubmarketWithSin,
        period: DailyMonthlyPeriod = DailyMonthlyPeriod.DAILY,
        limit: int = 30,
        version: ApiVersion = "v1",
    ) -> SdkResponse[LoadAverageByPeriodData]:
        _check_range("limit", limit, 1, 1825)
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/load/average-by-submarket-by-period",
            params={"submarket": submarket, "period": period, "limit": limit},
            data_type=LoadAverageByPeriodData,
        )

    def hourly_monthly_average(
        self,
        submarket: SubmarketWithSin,
        *,
        version: ApiVersion = "v1",
    ) -> SdkResponse[HourlyMonthlyAverageData]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/load/hourly-monthly-average/{submarket.value}",
            params={},
            data_type=HourlyMonthlyAverageData,
        )