from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import Session

from src.infrastructure.config import config

common_pool_settings = {
    'pool_pre_ping': True,
    'pool_size': 10,
    'max_overflow': 20,
    'pool_reset_on_return': 'commit',
}

engine = create_async_engine(
    config.POSTGRESQL.URI, pool_recycle=1800, **common_pool_settings
)


class PSQLSession(Session):
    def get_bind(self, mapper=None, clause=None, **kw):
        return engine.sync_engine


_async_session = async_sessionmaker(
    autocommit=False,
    autoflush=True,
    expire_on_commit=False,
    class_=AsyncSession,
    sync_session_class=PSQLSession,
)


async def get_session():
    async with _async_session() as session:
        yield session
