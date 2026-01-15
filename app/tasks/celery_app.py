"""
Celery application and periodic tasks.
"""

import asyncio
import time
import logging
from celery import Celery
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import get_settings
from app.models import PriceRecord
from app.client.deribit import DeribitClient


settings = get_settings()
logger = logging.getLogger(__name__)

# Create Celery app
celery_app = Celery(
    "deribit_tracker",
    broker=settings.redis_url,
    backend=settings.redis_url
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    beat_schedule={
        "fetch-prices-every-minute": {
            "task": "app.tasks.celery_app.fetch_prices",
            "schedule": 60.0,  # Every 60 seconds
        },
    },
)

# Sync database engine for Celery (Celery workers are sync)
sync_engine = create_engine(settings.database_url_sync)
SyncSessionLocal = sessionmaker(bind=sync_engine)


async def _fetch_and_save_prices() -> dict:
    """
    Async function to fetch prices from Deribit and save to database.
    
    Returns:
        Dictionary with fetched prices.
    """
    current_timestamp = int(time.time())
    prices_fetched = {}
    
    async with DeribitClient(settings.deribit_api_url) as client:
        # Fetch BTC price
        try:
            btc_price = await client.get_btc_price()
            prices_fetched["btc_usd"] = btc_price
            logger.info(f"Fetched BTC price: {btc_price}")
        except Exception as e:
            logger.error(f"Failed to fetch BTC price: {e}")
            btc_price = None
        
        # Fetch ETH price
        try:
            eth_price = await client.get_eth_price()
            prices_fetched["eth_usd"] = eth_price
            logger.info(f"Fetched ETH price: {eth_price}")
        except Exception as e:
            logger.error(f"Failed to fetch ETH price: {e}")
            eth_price = None
    
    # Save to database (sync operation)
    with SyncSessionLocal() as session:
        if btc_price is not None:
            btc_record = PriceRecord(
                ticker="btc_usd",
                price=btc_price,
                timestamp=current_timestamp
            )
            session.add(btc_record)
        
        if eth_price is not None:
            eth_record = PriceRecord(
                ticker="eth_usd",
                price=eth_price,
                timestamp=current_timestamp
            )
            session.add(eth_record)
        
        session.commit()
        logger.info(f"Saved prices to database at timestamp {current_timestamp}")
    
    return prices_fetched


@celery_app.task(name="app.tasks.celery_app.fetch_prices")
def fetch_prices() -> dict:
    """
    Celery task to fetch cryptocurrency prices from Deribit.
    
    This task runs every minute and saves BTC/USD and ETH/USD prices
    to the PostgreSQL database.
    
    Returns:
        Dictionary with fetched prices.
    """
    logger.info("Starting price fetch task...")
    
    # Run async function in sync context
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        result = loop.run_until_complete(_fetch_and_save_prices())
        return result
    finally:
        loop.close()
