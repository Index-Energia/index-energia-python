from index_energia.enums import AveragePeriodType, NormalizedSubmarket
from index_energia.models.common import DataStatus, SdkModel


class PldPrice(SdkModel):
    date: str
    submarket: NormalizedSubmarket
    price: float
    full_date: str


class PldPricingData(SdkModel):
    data: list[PldPrice]
    data_status: DataStatus | None = None


class AveragePrice(SdkModel):
    date: str
    submarket: NormalizedSubmarket
    average_price: float | None = None
    period_type: AveragePeriodType | None = None


class PldAverageData(SdkModel):
    data: list[AveragePrice]
    data_status: DataStatus | None = None


class CmoPrice(SdkModel):
    date: str
    submarket: NormalizedSubmarket
    price: float | None = None


class CmoPricingData(SdkModel):
    data: list[CmoPrice]
    recent_date: str | None = None
    data_status: DataStatus | None = None


class CmoAverageData(SdkModel):
    data: list[AveragePrice]
    data_status: DataStatus | None = None
