"""
Async Deribit API client using aiohttp.
"""

import aiohttp
from typing import Optional


class DeribitClientError(Exception):
    """Custom exception for Deribit API errors."""
    pass


class DeribitClient:
    """
    Async HTTP client for Deribit API.
    
    Uses aiohttp to make asynchronous requests to the Deribit exchange API.
    Designed for fetching index prices (btc_usd, eth_usd).
    """
    
    def __init__(self, base_url: str = "https://www.deribit.com/api/v2"):
        """
        Initialize Deribit client.
        
        Args:
            base_url: Base URL for Deribit API.
        """
        self._base_url = base_url.rstrip("/")
        self._session: Optional[aiohttp.ClientSession] = None
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session."""
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession()
        return self._session
    
    async def close(self) -> None:
        """Close the aiohttp session."""
        if self._session and not self._session.closed:
            await self._session.close()
    
    async def __aenter__(self) -> "DeribitClient":
        """Async context manager entry."""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Async context manager exit."""
        await self.close()
    
    async def get_index_price(self, index_name: str) -> dict:
        """
        Fetch current index price for a given currency pair.
        
        Args:
            index_name: Index name (e.g., 'btc_usd', 'eth_usd').
            
        Returns:
            Dictionary with 'index_price' and 'estimated_delivery_price'.
            
        Raises:
            DeribitClientError: If API request fails.
        """
        session = await self._get_session()
        url = f"{self._base_url}/public/get_index_price"
        params = {"index_name": index_name}
        
        try:
            async with session.get(url, params=params) as response:
                if response.status != 200:
                    raise DeribitClientError(
                        f"API request failed with status {response.status}"
                    )
                
                data = await response.json()
                
                if "error" in data:
                    raise DeribitClientError(
                        f"API error: {data['error'].get('message', 'Unknown error')}"
                    )
                
                return data.get("result", {})
                
        except aiohttp.ClientError as e:
            raise DeribitClientError(f"Network error: {str(e)}") from e
    
    async def get_btc_price(self) -> float:
        """
        Fetch current BTC/USD index price.
        
        Returns:
            Current BTC/USD index price.
        """
        result = await self.get_index_price("btc_usd")
        return result.get("index_price", 0.0)
    
    async def get_eth_price(self) -> float:
        """
        Fetch current ETH/USD index price.
        
        Returns:
            Current ETH/USD index price.
        """
        result = await self.get_index_price("eth_usd")
        return result.get("index_price", 0.0)
