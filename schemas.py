from pydantic import BaseModel


class CustomerCreate(BaseModel):
    name: str
    mobile: str
    pan: str

class CreditScoreUpdate(BaseModel):
    cibil_score: int

class CreditGapCreate(BaseModel):
    factor: str
    current_value: str
    ideal_value: str
    impact: str
    estimated_score_gain: int
    action_description: str
class OfferCreate(BaseModel):
    lender: str
    amount: int
    interest_rate: int
    tenure_months: int
    min_score_required: int

class OfferStatusUpdate(BaseModel):
    status: str
class EMICalculateRequest(BaseModel):
    loan_amount: float
    interest_rate: float
    tenure_months: int