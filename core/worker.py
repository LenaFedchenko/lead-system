import asyncio
import json
from datetime import datetime, timedelta, timezone


from sqlalchemy import select

from shared.config import REDIS_QUEUE_NAME
from shared.database import AsyncSessionLocal
from shared.models import Lead
from shared.redis_client import redis_client


async def process_lead(lead_data: dict):
    async with AsyncSessionLocal() as db:
        ten_minutes_ago = (datetime.now(timezone.utc) - timedelta(minutes=10)).replace(tzinfo=None)

        result = await db.execute(
            select(Lead).where(
                Lead.name == lead_data["name"],
                Lead.phone == lead_data["phone"],
                Lead.offer_id == lead_data["offer_id"],
                Lead.affiliate_id == lead_data["affiliate_id"],
                Lead.created_at >= ten_minutes_ago,
            )
        )
        existing_lead = result.scalar_one_or_none()

        if existing_lead is not None:
            return

        lead = Lead(
            name=lead_data["name"],
            phone=lead_data["phone"],
            country=lead_data["country"],
            offer_id=lead_data["offer_id"],
            affiliate_id=lead_data["affiliate_id"],
        )

        db.add(lead)
        await db.commit()


async def worker():
    while True:
        _, lead_json = await redis_client.blpop(REDIS_QUEUE_NAME)
        lead_data = json.loads(lead_json)
        await process_lead(lead_data)


if __name__ == "__main__":
    asyncio.run(worker())
