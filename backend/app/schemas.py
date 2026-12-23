from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field, HttpUrl


class ServiceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    url: HttpUrl
    tier: Literal["CRITICAL", "HIGH", "STANDARD"] = "STANDARD"
    check_interval_s: int = Field(default=60, ge=10, le=3600)


class ServiceOut(BaseModel):
    id: int
    name: str
    url: str
    tier: str
    check_interval_s: int
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class DependencyCreate(BaseModel):
    downstream_id: int
