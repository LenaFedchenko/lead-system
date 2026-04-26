from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.config import JWT_ALGORITHM, JWT_SECRET
from shared.database import get_db
from shared.models import Affiliate


security = HTTPBearer()


async def get_current_affiliate(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
):
    token = credentials.credentials

    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        affiliate_id = payload.get("id")
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )

    if affiliate_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token payload missing affiliate id",
        )

    result = await db.execute(
        select(Affiliate).where(Affiliate.id == affiliate_id)
    )
    affiliate = result.scalar_one_or_none()

    if affiliate is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Affiliate not found",
        )

    return affiliate
