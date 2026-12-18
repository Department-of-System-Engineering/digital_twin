from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class TrayEvent(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    tray_id:  int      = Field(..., gt=0)
    prod_id:  int      = Field(..., gt=0)
    asset_id: int      = Field(..., gt=0)
    time:     datetime
    status:   Literal["arrived", "departed"]


class TrayEventResponse(BaseModel):
    received: bool
    event_id: int
    tray_id:  int
    status:   str