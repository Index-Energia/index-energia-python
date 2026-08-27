from typing import Literal

from index_energia._http import HttpTransport
from index_energia.enums import (
    DailyHourlyPeriod,
    DailyMonthlyHourlyPeriod,
    DailyMonthlyYearlyPeriod,
    Submarket,
)
from index_energia.errors import UnsupportedApiVersionError
from index_energia.models.v1.pricing import (
    CmoAverageData,
    CmoPricingData,
    PldAverageData,
    PldPricingData,
)
from index_energia.response import SdkResponse

ApiVersion = Literal["v1"]


def _version_path(version: ApiVersion) -> str:
    if version != "v1":
        raise UnsupportedApiVersionError(f"Unsupported API version: {version}")
    return version


class PldResource:
    def __init__(self, transport: HttpTransport) -> None:
        self._transport = transport

    def prices(
        self,
        *,
        limit: int,
        period: DailyMonthlyHourlyPeriod,
        submarket: Submarket | None = None,
        version: ApiVersion = "v1",
    ) -> SdkResponse[PldPricingData]:
        """Return PLD prices from CCEE."""
        return self._transport.get(
            f"/{_version_path(version)}/data/ccee/pld",
            params={"limit": limit, "period": period, "submarket": submarket},
            data_type=PldPricingData,
        )

    def average(
        self,
        *,
        limit: int,
        period: DailyMonthlyYearlyPeriod,
        version: ApiVersion = "v1",
    ) -> SdkResponse[PldAverageData]:
        """Return average PLD prices from CCEE."""
        return self._transport.get(
            f"/{_version_path(version)}/data/ccee/pld/average",
            params={"limit": limit, "period": period},
            data_type=PldAverageData,
        )


class CmoResource:
    def __init__(self, transport: HttpTransport) -> None:
        self._transport = transport

    def prices(
        self,
        *,
        days: int,
        frequency: DailyHourlyPeriod = DailyHourlyPeriod.HOURLY,
        submarket: Submarket | None = None,
        version: ApiVersion = "v1",
    ) -> SdkResponse[CmoPricingData]:
        """Return CMO prices from ONS."""
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/cmo",
            params={"days": days, "frequency": frequency, "submarket": submarket},
            data_type=CmoPricingData,
        )

    def average(
        self,
        *,
        limit: int,
        period: DailyMonthlyYearlyPeriod,
        version: ApiVersion = "v1",
    ) -> SdkResponse[CmoAverageData]:
        """Return average CMO prices from ONS."""
        if not 1 <= limit <= 1825:
            raise ValueError("limit must be between 1 and 1825")
        return self._transport.get(
            f"/{_version_path(version)}/data/ons/cmo/average",
            params={"limit": limit, "period": period},
            data_type=CmoAverageData,
        )
