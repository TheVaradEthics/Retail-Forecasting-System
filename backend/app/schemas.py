from __future__ import annotations

from pydantic import BaseModel, Field


class ForecastInput(BaseModel):
    store_id: str = Field(..., examples=['STORE_01'])
    item_id: str = Field(..., examples=['ITEM_001'])
    horizon_days: int = Field(14, ge=1, le=60)


class ReplenishmentInput(ForecastInput):
    on_hand: float = Field(..., ge=0)
    lead_time_days: int = Field(..., ge=1, le=60)
    annual_demand: float = Field(5000, ge=0)
    ordering_cost: float = Field(150, ge=0)
    unit_cost: float = Field(60, ge=0)
    holding_cost_rate: float = Field(0.22, ge=0.01, le=1.0)
    service_level: float = Field(0.95, ge=0.5, le=0.999)
