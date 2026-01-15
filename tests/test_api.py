"""
Unit tests for API endpoints.
"""

import pytest
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.models import PriceRecord


# Mock database session
class MockSession:
    """Mock database session for testing."""
    
    def __init__(self, records=None):
        self.records = records or []
    
    async def execute(self, query):
        return MockResult(self.records)
    
    async def close(self):
        pass


class MockResult:
    """Mock SQLAlchemy result."""
    
    def __init__(self, records):
        self._records = records
    
    def scalars(self):
        return self
    
    def all(self):
        return self._records
    
    def scalar_one_or_none(self):
        return self._records[0] if self._records else None


@pytest.fixture
def sample_records():
    """Create sample price records for testing."""
    records = []
    for i, (ticker, price) in enumerate([
        ("btc_usd", 45000.0),
        ("btc_usd", 45100.0),
        ("eth_usd", 3000.0),
    ]):
        record = PriceRecord(
            id=i + 1,
            ticker=ticker,
            price=price,
            timestamp=1700000000 + i * 60
        )
        records.append(record)
    return records


class TestPricesAPI:
    """Test cases for price API endpoints."""
    
    @pytest.mark.asyncio
    async def test_get_all_prices(self, sample_records):
        """Test GET /prices endpoint."""
        btc_records = [r for r in sample_records if r.ticker == "btc_usd"]
        
        async def mock_get_db():
            yield MockSession(btc_records)
        
        with patch("app.api.prices.get_db", mock_get_db):
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/prices", params={"ticker": "btc_usd"})
        
        assert response.status_code == 200
        data = response.json()
        assert data["ticker"] == "btc_usd"
        assert data["count"] == 2
        assert len(data["data"]) == 2
    
    @pytest.mark.asyncio
    async def test_get_latest_price(self, sample_records):
        """Test GET /prices/latest endpoint."""
        btc_records = [r for r in sample_records if r.ticker == "btc_usd"]
        
        async def mock_get_db():
            yield MockSession(btc_records[:1])  # Only first record
        
        with patch("app.api.prices.get_db", mock_get_db):
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/prices/latest", params={"ticker": "btc_usd"})
        
        assert response.status_code == 200
        data = response.json()
        assert data["ticker"] == "btc_usd"
        assert data["price"] == 45000.0
    
    @pytest.mark.asyncio
    async def test_get_latest_price_not_found(self):
        """Test GET /prices/latest with no data."""
        async def mock_get_db():
            yield MockSession([])
        
        with patch("app.api.prices.get_db", mock_get_db):
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/prices/latest", params={"ticker": "unknown"})
        
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_get_prices_by_date_filter(self, sample_records):
        """Test GET /prices/filter endpoint."""
        async def mock_get_db():
            yield MockSession(sample_records[:1])
        
        with patch("app.api.prices.get_db", mock_get_db):
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get(
                    "/prices/filter",
                    params={
                        "ticker": "btc_usd",
                        "start_date": 1699999999,
                        "end_date": 1700000001
                    }
                )
        
        assert response.status_code == 200
        data = response.json()
        assert data["ticker"] == "btc_usd"
        assert data["count"] == 1
    
    @pytest.mark.asyncio
    async def test_missing_ticker_parameter(self):
        """Test that missing ticker parameter returns 422."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/prices")
        
        assert response.status_code == 422  # Validation error
    
    @pytest.mark.asyncio
    async def test_health_endpoint(self):
        """Test health check endpoint."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/health")
        
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
