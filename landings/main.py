import json

from fastapi import Depends, FastAPI, HTTPException

from shared.auth import get_current_affiliate
from shared.config import REDIS_QUEUE_NAME
from shared.redis_client import redis_client
from shared.schemas import LeadCreate


app = FastAPI(
    title="Landings Service",
    description="Service for accepting leads from landings",
)


@app.get("/")
async def root():
    return {
        "service": "landings",
        "status": "successful",
    }


@app.post("/lead")
async def create_lead(lead: LeadCreate, current_affiliate=Depends(get_current_affiliate)):
    if lead.affiliate_id != current_affiliate.id:
        raise HTTPException(403, "affiliate_id does not match token")

    lead_data = lead.model_dump()

    await redis_client.rpush(
        REDIS_QUEUE_NAME,
        json.dumps(lead_data, ensure_ascii=False),
    )

    return {
        "status": "ok",
        "message": "Lead accepted",
    }
