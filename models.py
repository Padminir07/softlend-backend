from sqlalchemy import Column, Integer, String
from database import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    mobile = Column(String)
    pan = Column(String)
    cibil_score = Column(Integer, default=0)


class CreditGap(Base):
    __tablename__ = "credit_gaps"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer)
    factor = Column(String)
    current_value = Column(String)
    ideal_value = Column(String)
    impact = Column(String)
    estimated_score_gain = Column(Integer)
    action_description = Column(String)
    status = Column(String, default="open")
    resolved_at = Column(String, default="")
class Offer(Base):
    __tablename__ = "offers"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer)

    lender = Column(String)
    amount = Column(Integer)
    interest_rate = Column(Integer)
    tenure_months = Column(Integer)

    min_score_required = Column(Integer)

    status = Column(String, default="pending")