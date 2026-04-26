from pydantic import BaseModel, Field


class LeadCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    phone: str = Field(..., min_length=5, max_length=25)
    country: str = Field(..., min_length=2, max_length=2)
    offer_id: int
    affiliate_id: int
