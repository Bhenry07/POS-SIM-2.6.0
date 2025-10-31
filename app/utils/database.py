"""
Database configuration and session management for POS-Sim-UI
Supports both SQLite (development) and PostgreSQL (production)
"""

import os
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import StaticPool

# Get database URL from environment variable or use SQLite default
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite+aiosqlite:///./data/pos_sim.db"  # Default: SQLite in data folder
)

# For SQLite, we need special configuration for async
engine_kwargs = {}
if DATABASE_URL.startswith("sqlite"):
    engine_kwargs = {
        "connect_args": {"check_same_thread": False},
        "poolclass": StaticPool,  # SQLite doesn't support connection pooling the same way
    }
else:
    # PostgreSQL connection pooling
    engine_kwargs = {
        "pool_size": 5,
        "max_overflow": 10,
        "pool_pre_ping": True,  # Verify connections before using
        "pool_recycle": 3600,  # Recycle connections after 1 hour
    }

# Create async engine
engine = create_async_engine(
    DATABASE_URL,
    echo=False,  # Set to True for SQL query logging during development
    future=True,
    **engine_kwargs
)

# Create async session maker
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# Base class for all database models
Base = declarative_base()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency function to get database session.
    
    Usage in FastAPI route:
        @app.get("/users")
        async def get_users(db: AsyncSession = Depends(get_db)):
            result = await db.execute(select(User))
            return result.scalars().all()
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            # Only commit if there are pending changes
            if session.in_transaction():
                await session.commit()
        except Exception:
            await session.rollback()
            raise


async def init_db():
    """
    Initialize the database by creating all tables.
    This should be called during application startup.
    """
    async with engine.begin() as conn:
        # Import all models here to ensure they're registered
        from app.models.auth import User, Profile, Permission, ProfilePermission, UserPermission, UserProfile, AuditLog, UserPreferences
        
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)
        print("✅ Database tables created successfully")


async def close_db():
    """
    Close database connections.
    This should be called during application shutdown.
    """
    await engine.dispose()
    print("✅ Database connections closed")


async def check_db_health() -> dict:
    """
    Check database connectivity and return health status.
    Returns a dict with connection status and database info.
    """
    from sqlalchemy import text
    
    try:
        async with AsyncSessionLocal() as session:
            # Try a simple query
            result = await session.execute(text("SELECT 1"))
            result.scalar()
            
            # Get database info
            db_type = "SQLite" if DATABASE_URL.startswith("sqlite") else "PostgreSQL"
            
            return {
                "status": "healthy",
                "database_type": db_type,
                "database_url": DATABASE_URL.split("@")[-1] if "@" in DATABASE_URL else DATABASE_URL.split("///")[-1],
                "connected": True
            }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "connected": False
        }


# Database utility functions
async def execute_raw_sql(sql: str, params: dict = None):
    """Execute raw SQL query (for migrations, manual operations)"""
    async with AsyncSessionLocal() as session:
        result = await session.execute(sql, params or {})
        await session.commit()
        return result


async def get_table_count(table_name: str) -> int:
    """Get count of rows in a specific table"""
    async with AsyncSessionLocal() as session:
        result = await session.execute(f"SELECT COUNT(*) FROM {table_name}")
        return result.scalar()


# Export commonly used items
__all__ = [
    "engine",
    "AsyncSessionLocal",
    "Base",
    "get_db",
    "init_db",
    "close_db",
    "check_db_health",
    "DATABASE_URL"
]
