"""
Pydantic schemas for API request/response validation.
"""

from typing import Optional, List
from pydantic import BaseModel, Field


class PriceRecordSchema(BaseModel):
    """Schema for a single price record."""
    
    id: int
    ticker: str = Field(..., description="Currency ticker (e.g., btc_usd, eth_usd)")
    price: float = Field(..., description="Index price value")
    timestamp: int = Field(..., description="UNIX timestamp when price was recorded")
    
    class Config:
        from_attributes = True


class PriceRecordListResponse(BaseModel):
    """Schema for list of price records response."""
    
    ticker: str
    count: int
    data: List[PriceRecordSchema]


class LatestPriceResponse(BaseModel):
    """Schema for latest price response."""
    
    ticker: str
    price: float
    timestamp: int


class DateFilterParams(BaseModel):
    """Schema for date filter parameters."""
    
    ticker: str = Field(..., description="Currency ticker (required)")
    start_date: Optional[int] = Field(None, description="Start UNIX timestamp (inclusive)")
    end_date: Optional[int] = Field(None, description="End UNIX timestamp (inclusive)")
