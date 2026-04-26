from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, func
from shared.database import Base

# таблица для партнеров
class Affiliate(Base):
    __tablename__ = "affiliates"
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)

# таблица для офферов
class Offer(Base):
    __tablename__ = "offers"
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)

# таблица для лидов
class Lead(Base):
    __tablename__ = "leads"
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    phone = Column(String(25), nullable= False)
    country = Column(String(2), nullable=False)
    offer_id = Column(Integer, ForeignKey("offers.id"), nullable=False)
    affiliate_id = Column(Integer, ForeignKey("affiliates.id"), nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable= False)
