from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TrayEvent(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    nfc_tag_id:  str      = Field(..., min_length=1)
    instance_id: int      = Field(..., gt=0)
    order_id:    int      = Field(..., gt=0)
    asset_id:    int      = Field(..., gt=0)
    time:        datetime
    status:      str      = Field(..., pattern="^(arrived|departed)$")


class TrayEventResponse(BaseModel):
    received:   bool
    event_id:   int
    nfc_tag_id: str
    status:     str

class SensorEvent(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    asset_id: int = Field(..., gt=0)
    value:    int = Field(..., ge=0, le=1)
    time:     datetime


class SensorEventResponse(BaseModel):
    received: bool
    event_id: int
    asset_id: int
    value:    int

    