"""
Database configuration for JitsiBot Platform
PostgreSQL connection with SQLAlchemy async
"""
import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import NullPool
from .models import Base

# Database URL from environment
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://jitsibot:changeme@localhost:5432/jitsibot_db"
)

# Create async engine
engine = create_async_engine(
    DATABASE_URL,
    echo=False,  # Set to True for SQL logging
    poolclass=NullPool,  # Disable connection pooling for simplicity
    future=True
)

# Create session maker
async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)


async def get_db() -> AsyncSession:
    """
    Dependency for FastAPI endpoints
    Provides database session and handles cleanup

    Usage:
        @app.get("/api/personas")
        async def list_personas(db: AsyncSession = Depends(get_db)):
            ...
    """
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """
    Initialize database - create all tables
    Should be called on application startup
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Database initialized successfully")


async def drop_db():
    """
    Drop all tables - USE WITH CAUTION
    Only for development/testing
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    print("Database dropped successfully")
