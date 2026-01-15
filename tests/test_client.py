"""
Unit tests for Deribit API client.
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
import aiohttp

from app.client.deribit import DeribitClient, DeribitClientError


class TestDeribitClient:
    """Test cases for DeribitClient class."""
    
    @pytest.fixture
    def client(self):
        """Create a DeribitClient instance for testing."""
        return DeribitClient(base_url="https://test.deribit.com/api/v2")
    
    @pytest.mark.asyncio
    async def test_get_index_price_success(self, client):
        """Test successful index price fetch."""
        mock_response = MagicMock()
        mock_response.status = 200
        mock_response.json = AsyncMock(return_value={
            "jsonrpc": "2.0",
            "result": {
                "index_price": 45000.0,
                "estimated_delivery_price": 45001.0
            }
        })
        
        with patch.object(aiohttp.ClientSession, 'get') as mock_get:
            mock_get.return_value.__aenter__ = AsyncMock(return_value=mock_response)
            mock_get.return_value.__aexit__ = AsyncMock(return_value=None)
            
            result = await client.get_index_price("btc_usd")
            
            assert result["index_price"] == 45000.0
            assert result["estimated_delivery_price"] == 45001.0
        
        await client.close()
    
    @pytest.mark.asyncio
    async def test_get_index_price_api_error(self, client):
        """Test API error handling."""
        mock_response = MagicMock()
        mock_response.status = 200
        mock_response.json = AsyncMock(return_value={
            "error": {
                "code": 10001,
                "message": "Invalid index name"
            }
        })
        
        with patch.object(aiohttp.ClientSession, 'get') as mock_get:
            mock_get.return_value.__aenter__ = AsyncMock(return_value=mock_response)
            mock_get.return_value.__aexit__ = AsyncMock(return_value=None)
            
            with pytest.raises(DeribitClientError) as exc_info:
                await client.get_index_price("invalid_ticker")
            
            assert "Invalid index name" in str(exc_info.value)
        
        await client.close()
    
    @pytest.mark.asyncio
    async def test_get_index_price_http_error(self, client):
        """Test HTTP error handling."""
        mock_response = MagicMock()
        mock_response.status = 500
        
        with patch.object(aiohttp.ClientSession, 'get') as mock_get:
            mock_get.return_value.__aenter__ = AsyncMock(return_value=mock_response)
            mock_get.return_value.__aexit__ = AsyncMock(return_value=None)
            
            with pytest.raises(DeribitClientError) as exc_info:
                await client.get_index_price("btc_usd")
            
            assert "status 500" in str(exc_info.value)
        
        await client.close()
    
    @pytest.mark.asyncio
    async def test_get_btc_price(self, client):
        """Test BTC price convenience method."""
        mock_response = MagicMock()
        mock_response.status = 200
        mock_response.json = AsyncMock(return_value={
            "result": {"index_price": 50000.0}
        })
        
        with patch.object(aiohttp.ClientSession, 'get') as mock_get:
            mock_get.return_value.__aenter__ = AsyncMock(return_value=mock_response)
            mock_get.return_value.__aexit__ = AsyncMock(return_value=None)
            
            price = await client.get_btc_price()
            
            assert price == 50000.0
        
        await client.close()
    
    @pytest.mark.asyncio
    async def test_get_eth_price(self, client):
        """Test ETH price convenience method."""
        mock_response = MagicMock()
        mock_response.status = 200
        mock_response.json = AsyncMock(return_value={
            "result": {"index_price": 3000.0}
        })
        
        with patch.object(aiohttp.ClientSession, 'get') as mock_get:
            mock_get.return_value.__aenter__ = AsyncMock(return_value=mock_response)
            mock_get.return_value.__aexit__ = AsyncMock(return_value=None)
            
            price = await client.get_eth_price()
            
            assert price == 3000.0
        
        await client.close()
    
    @pytest.mark.asyncio
    async def test_context_manager(self):
        """Test async context manager usage."""
        async with DeribitClient() as client:
            assert client._session is None  # Session not created until first request
        
        # Session should be closed after exiting context
