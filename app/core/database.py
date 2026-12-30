import logging

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import database_url
from app.models import Base

logger = logging.getLogger("pythonBE")

url, connect_args = database_url()
engine = create_async_engine(url, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    try:
        async with engine.begin() as conn:
            await conn.exec_driver_sql(
                "CREATE UNIQUE INDEX IF NOT EXISTS teams_name_unique ON teams (lower(team_name))"
            )
    except Exception as e:
        logger.warning("duplicate team names not blocked at database level: %s", e)
    logger.info("database ready (%s)", url)


async def get_session():
    async with SessionLocal() as session:
        yield session
