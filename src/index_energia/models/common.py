from datetime import datetime

from pydantic import BaseModel, ConfigDict


class SdkModel(BaseModel):
    model_config = ConfigDict(extra="allow")


class DataStatus(SdkModel):
    title: str | None = None
    message: str
    status: str
    created_at: datetime
    updated_at: datetime
