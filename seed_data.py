import asyncio

from sqlalchemy import select

from shared.database import AsyncSessionLocal
from shared.models import Affiliate, Offer


async def seed_data():
    async with AsyncSessionLocal() as db:
        affiliate_result = await db.execute(
            select(Affiliate).where(Affiliate.id == 1)
        )
        affiliate = affiliate_result.scalar_one_or_none()

        if affiliate is None:
            db.add(Affiliate(id=1, name="Test Affiliate"))

        offer_result = await db.execute(
            select(Offer).where(Offer.id == 1)
        )
        offer = offer_result.scalar_one_or_none()

        if offer is None:
            db.add(Offer(id=1, name="Test Offer"))

        await db.commit()


if __name__ == "__main__":
    asyncio.run(seed_data())
