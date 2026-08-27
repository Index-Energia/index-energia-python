import json
from collections.abc import Mapping, Sequence
from typing import Literal, TypeAlias, TypeVar

from pydantic import BaseModel

from index_energia._http import HttpTransport
from index_energia.enums import DailyMonthlyPeriod, Submarket
from index_energia.errors import UnsupportedApiVersionError
from index_energia.models.v1.reservoirs import (
    DailyReservoirData,
    ReservoirSearchData,
    ReservoirsEarmEnaData,
    ReservoirsFullHistoryData,
    ReservoirsHistoryData,
    ReservoirsHourlyAnalysisData,
    ReservoirsHourlyTrackingData,
    ReservoirsOverviewData,
)
from index_energia.response import SdkResponse

ApiVersion = Literal["v1"]
FilterValue: TypeAlias = str | int | float | bool | None
ReservoirFilter: TypeAlias = Mapping[str, FilterValue]
DataT = TypeVar("DataT", bound=BaseModel)


def _version_path(version: ApiVersion) -> str:
    if version != "v1":
        raise UnsupportedApiVersionError(f"Unsupported API version: {version}")
    return version


def _check_range(name: str, value: int, minimum: int, maximum: int) -> None:
    if not minimum <= value <= maximum:
        raise ValueError(f"{name} must be between {minimum} and {maximum}")


def _filters_json(filters: Sequence[ReservoirFilter]) -> str:
    return json.dumps(list(filters), ensure_ascii=False, separators=(",", ":"))


class ReservoirsResource:
    def __init__(self, transport: HttpTransport) -> None:
        self._transport = transport

    def overview(self, *, version: ApiVersion = "v1") -> SdkResponse[ReservoirsOverviewData]:
        return self._get_without_params("", version, ReservoirsOverviewData)

    def history(self, *, version: ApiVersion = "v1") -> SdkResponse[ReservoirsHistoryData]:
        return self._get_without_params("/history", version, ReservoirsHistoryData)

    def history_full(
        self,
        *,
        submarket: Submarket | None = None,
        frequency: DailyMonthlyPeriod = DailyMonthlyPeriod.MONTHLY,
        limit: int = 0,
        version: ApiVersion = "v1",
    ) -> SdkResponse[ReservoirsFullHistoryData]:
        if limit != 0:
            _check_range("limit", limit, 1, 1825)
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/reservoirs/history-full",
            params={"submarket": submarket, "frequency": frequency, "limit": limit},
            data_type=ReservoirsFullHistoryData,
        )

    def daily(
        self,
        *,
        reservoir: str,
        days: int = 7,
        version: ApiVersion = "v1",
    ) -> SdkResponse[DailyReservoirData]:
        _check_range("days", days, 1, 365)
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/reservoirs/daily",
            params={"reservoir": reservoir, "days": days},
            data_type=DailyReservoirData,
        )

    def earm_and_ena_tracking(
        self, *, version: ApiVersion = "v1"
    ) -> SdkResponse[ReservoirsEarmEnaData]:
        return self._get_without_params(
            "/earm-and-ena-tracking", version, ReservoirsEarmEnaData
        )

    def hourly_analysis(
        self, *, version: ApiVersion = "v1"
    ) -> SdkResponse[ReservoirsHourlyAnalysisData]:
        return self._get_without_params(
            "/hourly-analysis", version, ReservoirsHourlyAnalysisData
        )

    def hourly_tracking(
        self,
        *,
        days: int = 7,
        page: int = 1,
        page_size: int = 8,
        filters: Sequence[ReservoirFilter] = (),
        search: str = "",
        version: ApiVersion = "v1",
    ) -> SdkResponse[ReservoirsHourlyTrackingData]:
        _check_range("days", days, 1, 90)
        if page < 1:
            raise ValueError("page must be greater than or equal to 1")
        _check_range("page_size", page_size, 1, 12)
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/reservoirs/hourly-tracking",
            params={
                "days": days,
                "page": page,
                "page_size": page_size,
                "filters": _filters_json(filters),
                "search": search,
            },
            data_type=ReservoirsHourlyTrackingData,
        )

    def search_hourly_tracking(
        self,
        *,
        search: str = "",
        days: int = 7,
        filters: Sequence[ReservoirFilter] = (),
        limit: int = 30,
        version: ApiVersion = "v1",
    ) -> SdkResponse[ReservoirSearchData]:
        _check_range("days", days, 1, 90)
        _check_range("limit", limit, 1, 30)
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/reservoirs/hourly-tracking-search",
            params={
                "search": search,
                "days": days,
                "filters": _filters_json(filters),
                "limit": limit,
            },
            data_type=ReservoirSearchData,
        )

    def _get_without_params(
        self,
        suffix: str,
        version: ApiVersion,
        data_type: type[DataT],
    ) -> SdkResponse[DataT]:
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/reservoirs{suffix}",
            params={},
            data_type=data_type,
        )