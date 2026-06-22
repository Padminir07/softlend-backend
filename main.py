from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from database import engine, SessionLocal
from models import Base, Customer, CreditGap, Offer
from schemas import (
    CustomerCreate,
    CreditScoreUpdate,
    CreditGapCreate,
    OfferCreate,
    OfferStatusUpdate,
    EMICalculateRequest
)
app = FastAPI()

Base.metadata.create_all(bind=engine)


# Database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Home API
@app.get("/")
def home():
    return {"message": "SoftLend Backend is running successfully!"}


# Create Customer
@app.post("/customers")
def create_customer(
    customer: CustomerCreate,
    db: Session = Depends(get_db)
):

    new_customer = Customer(
        name=customer.name,
        mobile=customer.mobile,
        pan=customer.pan
    )

    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)

    return {
        "message": "Customer created successfully",
        "customer_id": new_customer.id
    }


# Get All Customers
@app.get("/customers")
def get_customers(db: Session = Depends(get_db)):
    customers = db.query(Customer).all()
    return customers


# Update Credit Score
@app.put("/customers/{customer_id}/credit-score")
def update_credit_score(
    customer_id: int,
    score_data: CreditScoreUpdate,
    db: Session = Depends(get_db)
):

    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        return {"message": "Customer not found"}

    customer.cibil_score = score_data.cibil_score

    db.commit()

    return {
        "message": "Credit score updated successfully",
        "new_score": customer.cibil_score
    }


# Add Credit Gap
@app.post("/customers/{customer_id}/credit-gaps")
def create_credit_gap(
    customer_id: int,
    gap: CreditGapCreate,
    db: Session = Depends(get_db)
):

    new_gap = CreditGap(
        customer_id=customer_id,
        factor=gap.factor,
        current_value=gap.current_value,
        ideal_value=gap.ideal_value,
        impact=gap.impact,
        estimated_score_gain=gap.estimated_score_gain,
        action_description=gap.action_description
    )

    db.add(new_gap)
    db.commit()
    db.refresh(new_gap)

    return {
        "message": "Credit gap added successfully",
        "gap_id": new_gap.id
    }


# Get Credit Gaps for a Customer
@app.get("/customers/{customer_id}/credit-gaps")
def get_credit_gaps(
    customer_id: int,
    db: Session = Depends(get_db)
):

    gaps = db.query(CreditGap).filter(
        CreditGap.customer_id == customer_id
    ).all()

    return gaps

@app.patch("/credit-gaps/{gap_id}/resolve")
def resolve_credit_gap(
    gap_id: int,
    db: Session = Depends(get_db)
):

    gap = db.query(CreditGap).filter(
        CreditGap.id == gap_id
    ).first()

    if not gap:
        return {"message": "Credit gap not found"}

    # Prevent resolving twice
    if gap.status == "resolved":
        return {"message": "Credit gap already resolved"}

    # Find the customer
    customer = db.query(Customer).filter(
        Customer.id == gap.customer_id
    ).first()

    # Increase score
    customer.cibil_score += gap.estimated_score_gain

    # Update gap status
    gap.status = "resolved"
    gap.resolved_at = "completed"

    db.commit()

    return {
        "message": "Credit gap resolved successfully",
        "new_score": customer.cibil_score
    }
@app.get("/customers/{customer_id}/credit-profile")
def get_credit_profile(
    customer_id: int,
    db: Session = Depends(get_db)
):

    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        return {"message": "Customer not found"}

    gaps = db.query(CreditGap).filter(
        CreditGap.customer_id == customer_id
    ).all()

    open_gaps = [
        gap for gap in gaps
        if gap.status == "open"
    ]

    resolved_gaps = [
        gap for gap in gaps
        if gap.status == "resolved"
    ]

    potential_score = (
        customer.cibil_score +
        sum(gap.estimated_score_gain for gap in open_gaps)
    )

    return {
        "customer_name": customer.name,
        "current_score": customer.cibil_score,
        "open_gaps_count": len(open_gaps),
        "resolved_gaps_count": len(resolved_gaps),
        "potential_score": potential_score,
        "gaps": gaps
    }
@app.post("/customers/{customer_id}/offers")
def create_offer(
    customer_id: int,
    offer: OfferCreate,
    db: Session = Depends(get_db)
):

    new_offer = Offer(
        customer_id=customer_id,
        lender=offer.lender,
        amount=offer.amount,
        interest_rate=offer.interest_rate,
        tenure_months=offer.tenure_months,
        min_score_required=offer.min_score_required
    )

    db.add(new_offer)
    db.commit()
    db.refresh(new_offer)

    return {
        "message": "Offer created successfully",
        "offer_id": new_offer.id
    }
@app.get("/customers/{customer_id}/offers")
def get_offers(
    customer_id: int,
    db: Session = Depends(get_db)
):

    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        return {"message": "Customer not found"}

    offers = db.query(Offer).filter(
        Offer.customer_id == customer_id
    ).all()

    result = []

    for offer in offers:

        locked = customer.cibil_score < offer.min_score_required

        score_gap = max(
            0,
            offer.min_score_required - customer.cibil_score
        )

        result.append({
            "offer_id": offer.id,
            "lender": offer.lender,
            "amount": offer.amount,
            "interest_rate": offer.interest_rate,
            "tenure_months": offer.tenure_months,
            "min_score_required": offer.min_score_required,
            "locked": locked,
            "score_gap": score_gap,
            "status": offer.status
        })

    return result
@app.patch("/offers/{offer_id}/status")
def update_offer_status(
    offer_id: int,
    status_data: OfferStatusUpdate,
    db: Session = Depends(get_db)
):

    offer = db.query(Offer).filter(
        Offer.id == offer_id
    ).first()

    if not offer:
        return {"message": "Offer not found"}

    customer = db.query(Customer).filter(
        Customer.id == offer.customer_id
    ).first()

    new_status = status_data.status.lower()

    # Rule 1: pending -> active
    if offer.status == "pending" and new_status == "active":

        # Check score eligibility
        if customer.cibil_score < offer.min_score_required:
            return {
                "message": "Customer score is below minimum required score"
            }

        offer.status = "active"

    # Rule 2: active -> disbursed
    elif offer.status == "active" and new_status == "disbursed":
        offer.status = "disbursed"

    else:
        return {
            "message": "Invalid status transition"
        }

    db.commit()

    return {
        "message": "Offer status updated successfully",
        "new_status": offer.status
    }
@app.post("/emi/calculate")
def calculate_emi(data: EMICalculateRequest):

    principal = data.loan_amount
    annual_rate = data.interest_rate
    months = data.tenure_months

    monthly_rate = annual_rate / (12 * 100)

    emi = (
        principal
        * monthly_rate
        * (1 + monthly_rate) ** months
    ) / (
        (1 + monthly_rate) ** months - 1
    )

    total_payment = emi * months
    total_interest = total_payment - principal

    return {
        "monthly_emi": round(emi, 2),
        "total_payment": round(total_payment, 2),
        "total_interest": round(total_interest, 2)
    }
@app.delete("/customers/{customer_id}")
def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db)
):

    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        return {"message": "Customer not found"}

    # Delete all credit gaps of this customer
    credit_gaps = db.query(CreditGap).filter(
        CreditGap.customer_id == customer_id
    ).all()

    for gap in credit_gaps:
        db.delete(gap)

    # Delete all offers of this customer
    offers = db.query(Offer).filter(
        Offer.customer_id == customer_id
    ).all()

    for offer in offers:
        db.delete(offer)

    # Delete customer
    db.delete(customer)

    db.commit()

    return {
        "message": "Customer and related data deleted successfully"
    }
@app.delete("/credit-gaps/{gap_id}")
def delete_credit_gap(
    gap_id: int,
    db: Session = Depends(get_db)
):

    gap = db.query(CreditGap).filter(
        CreditGap.id == gap_id
    ).first()

    if not gap:
        return {"message": "Credit gap not found"}

    db.delete(gap)
    db.commit()

    return {
        "message": "Credit gap deleted successfully"
    }
@app.delete("/offers/{offer_id}")
def delete_offer(
    offer_id: int,
    db: Session = Depends(get_db)
):

    offer = db.query(Offer).filter(
        Offer.id == offer_id
    ).first()

    if not offer:
        return {"message": "Offer not found"}

    db.delete(offer)
    db.commit()

    return {
        "message": "Offer deleted successfully"
    }
    