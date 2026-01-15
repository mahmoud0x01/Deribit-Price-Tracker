"""
Price API endpoints.
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.database import get_db
from app.models import PriceRecord
from app.schemas import (
    PriceRecordSchema,
    PriceRecordListResponse,
    LatestPriceResponse
)


router = APIRouter(prefix="/prices", tags=["prices"])


@router.get("", response_model=PriceRecordListResponse)
async def get_all_prices(
    ticker: str = Query(..., description="Currency ticker (e.g., btc_usd, eth_usd)"),
    db: AsyncSession = Depends(get_db)
) -> PriceRecordListResponse:
    """
    Get all saved price data for a specified currency.
    
    Args:
        ticker: Currency ticker (required query parameter).
        db: Database session.
        
    Returns:
        List of all price records for the specified ticker.
    """
    query = (
        select(PriceRecord)
        .where(PriceRecord.ticker == ticker)
        .order_by(desc(PriceRecord.timestamp))
    )
    
    result = await db.execute(query)
    records = result.scalars().all()
    
    return PriceRecordListResponse(
        ticker=ticker,
        count=len(records),
        data=[PriceRecordSchema.model_validate(r) for r in records]
    )


@router.get("/latest", response_model=LatestPriceResponse)
async def get_latest_price(
    ticker: str = Query(..., description="Currency ticker (e.g., btc_usd, eth_usd)"),
    db: AsyncSession = Depends(get_db)
) -> LatestPriceResponse:
    """
    Get the latest price for a specified currency.
    
    Args:
        ticker: Currency ticker (required query parameter).
        db: Database session.
        
    Returns:
        Latest price record for the specified ticker.
        
    Raises:
        HTTPException: If no data found for the ticker.
    """
    query = (
        select(PriceRecord)
        .where(PriceRecord.ticker == ticker)
        .order_by(desc(PriceRecord.timestamp))
        .limit(1)
    )
    
    result = await db.execute(query)
    record = result.scalar_one_or_none()
    
    if record is None:
        raise HTTPException(
            status_code=404,
            detail=f"No price data found for ticker: {ticker}"
        )
    
    return LatestPriceResponse(
        ticker=record.ticker,
        price=record.price,
        timestamp=record.timestamp
    )


@router.get("/filter", response_model=PriceRecordListResponse)
async def get_prices_by_date(
    ticker: str = Query(..., description="Currency ticker (e.g., btc_usd, eth_usd)"),
    start_date: Optional[int] = Query(None, description="Start UNIX timestamp (inclusive)"),
    end_date: Optional[int] = Query(None, description="End UNIX timestamp (inclusive)"),
    db: AsyncSession = Depends(get_db)
) -> PriceRecordListResponse:
    """
    Get price data filtered by date range.
    
    Args:
        ticker: Currency ticker (required query parameter).
        start_date: Start UNIX timestamp (optional, inclusive).
        end_date: End UNIX timestamp (optional, inclusive).
        db: Database session.
        
    Returns:
        List of price records within the specified date range.
    """
    query = select(PriceRecord).where(PriceRecord.ticker == ticker)
    
    if start_date is not None:
        query = query.where(PriceRecord.timestamp >= start_date)
    
    if end_date is not None:
        query = query.where(PriceRecord.timestamp <= end_date)
    
    query = query.order_by(desc(PriceRecord.timestamp))
    
    result = await db.execute(query)
    records = result.scalars().all()
    
    return PriceRecordListResponse(
        ticker=ticker,
        count=len(records),
        data=[PriceRecordSchema.model_validate(r) for r in records]
    )
