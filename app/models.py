"""
SQLAlchemy database models.
"""

from sqlalchemy import Column, Integer, String, Float, Index

from app.database import Base


class PriceRecord(Base):
    """Model for storing cryptocurrency price data."""
    
    __tablename__ = "price_records"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    ticker = Column(String(20), nullable=False, index=True)
    price = Column(Float, nullable=False)
    timestamp = Column(Integer, nullable=False)  # UNIX timestamp
    
    # Composite index for efficient date range queries per ticker
    __table_args__ = (
        Index("ix_price_records_ticker_timestamp", "ticker", "timestamp"),
    )
    
    def __repr__(self) -> str:
        return f"<PriceRecord(ticker={self.ticker}, price={self.price}, timestamp={self.timestamp})>"
