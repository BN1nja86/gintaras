from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from config import DB_URL
from .UserModel import Client, Broker
from .base import Base

engine = create_async_engine(url=DB_URL, echo=True)
sessionmaker = async_sessionmaker(engine, expire_on_commit=False)


async def init_models():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)