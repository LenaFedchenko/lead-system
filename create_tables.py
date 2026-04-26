import asyncio

from shared.database import Base, engine
from shared.models import Affiliate, Offer, Lead


async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


if __name__ == "__main__":
    asyncio.run(create_tables())
