import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

# Async DB setup (uses asyncpg/postgres when DATABASE_URL is configured accordingly)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./acades.db")

engine = create_async_engine(
    DATABASE_URL,
    echo=False,
)

AsyncSessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False, class_=AsyncSession)
Base = declarative_base()

# Async dependency to get the DB session in FastAPI
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session