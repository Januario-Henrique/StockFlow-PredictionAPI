from datetime import date
from typing import List, Optional
from pydantic import BaseModel, Field

class HistoryPoint(BaseModel):
    date: date
    quantity_sold: int = Field(..., ge=0)
    revenue: Optional[float] = Field(default=None, ge=0.0)

class PredictRequest(BaseModel):
    product_id: int
    horizon_days: int = Field(default=7, ge=1, le=90)
    unit_price: Optional[float] = Field(default=None, ge=0.0)
    history: List[HistoryPoint] = Field(default_factory=list)

class DailyForecastPoint(BaseModel):
    date: date
    predicted_quantity: int = Field(..., ge=0)
    predicted_revenue: float = Field(..., ge=0.0)

class PredictResponse(BaseModel):
    product_id: int
    horizon_days: int 
    predicted_quantity: int = Field(..., ge=0)
    predicted_revenue: float = Field(..., ge=0.0)
    confidence: float = Field(..., ge=0.0, le=1.0)
    predictions: List[DailyForecastPoint]









