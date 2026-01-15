"""
FastAPI application entry point.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import init_db
from app.api.prices import router as prices_router


settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for startup/shutdown events."""
    # Startup: Initialize database tables
    await init_db()
    yield
    # Shutdown: Cleanup if needed


app = FastAPI(
    title="Deribit Price Tracker API",
    description=(
        "API for tracking BTC/USD and ETH/USD index prices from Deribit exchange. "
        "Prices are fetched every minute and stored in PostgreSQL database."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(prices_router)


@app.get("/", tags=["health"])
async def root():
    """Health check endpoint."""
    return {"status": "healthy", "service": "Deribit Price Tracker"}


@app.get("/health", tags=["health"])
async def health_check():
    """Detailed health check endpoint."""
    return {
        "status": "healthy",
        "service": "Deribit Price Tracker",
        "version": "1.0.0"
    }
