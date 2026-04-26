from datetime import date

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.auth import get_current_affiliate
from shared.database import get_db
from shared.models import Lead, Offer


app = FastAPI(
    title="Core Service",
    description="Service for processing leads and analytics",
)


def lead_to_dict(lead: Lead):
    return {
        "id": lead.id,
        "name": lead.name,
        "phone": lead.phone,
        "country": lead.country,
        "offer_id": lead.offer_id,
        "affiliate_id": lead.affiliate_id,
        "created_at": lead.created_at.isoformat() if lead.created_at else None,
    }


@app.get("/")
async def root():
    return {
        "service": "core",
        "status": "successful",
    }


@app.get("/leads")
async def get_leads(
    date_from: date,
    date_to: date,
    group: str,
    db: AsyncSession = Depends(get_db),
    current_affiliate=Depends(get_current_affiliate),
):
    if date_from > date_to:
        raise HTTPException(400, "date_from must be less than or equal to date_to")

    if group not in ("date", "offer"):
        raise HTTPException(400, "group must be date or offer")

    result = await db.execute(
        select(Lead).where(
            Lead.affiliate_id == current_affiliate.id,
            func.date(Lead.created_at) >= date_from,
            func.date(Lead.created_at) <= date_to,
        ).order_by(Lead.created_at.desc())
    )
    leads = result.scalars().all()

    if group == "date":
        grouped_data = {}

        for lead in leads:
            key = str(lead.created_at.date())

            if key not in grouped_data:
                grouped_data[key] = {
                    "date": key,
                    "count": 0,
                    "leads": [],
                }

            grouped_data[key]["count"] += 1
            grouped_data[key]["leads"].append(lead_to_dict(lead))

    else:
        grouped_data = {}
        offer_ids = {lead.offer_id for lead in leads}
        offers_map = {}

        if offer_ids:
            offers_result = await db.execute(
                select(Offer).where(Offer.id.in_(offer_ids))
            )
            offers = offers_result.scalars().all()
            offers_map = {offer.id: offer.name for offer in offers}

        for lead in leads:
            key = lead.offer_id

            if key not in grouped_data:
                grouped_data[key] = {
                    "offer_id": key,
                    "offer_name": offers_map.get(key),
                    "count": 0,
                    "leads": [],
                }

            grouped_data[key]["count"] += 1
            grouped_data[key]["leads"].append(lead_to_dict(lead))

    return {
        "affiliate_id": current_affiliate.id,
        "group": group,
        "date_from": str(date_from),
        "date_to": str(date_to),
        "total": len(leads),
        "items": list(grouped_data.values()),
    }
