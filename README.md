# SoftLend Backend

A FastAPI-based backend system for managing customer credit profiles, credit gaps, loan offers, and EMI calculations.

## Tech Stack

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- Uvicorn

---

## Features

### Customer Management
- Create Customer
- Get Customers
- Update Credit Score
- Delete Customer

### Credit Gap Management
- Create Credit Gap
- View Credit Gaps
- Resolve Credit Gap
- Delete Credit Gap

### Credit Profile
- View Customer Credit Profile

### Offer Management
- Create Loan Offer
- View Offers
- Update Offer Status
- Delete Offer

### EMI Calculator
- Calculate monthly EMI, total payment, and interest

---

## API Endpoints

### Customers

- `GET /customers`
- `POST /customers`
- `PUT /customers/{customer_id}/credit-score`
- `DELETE /customers/{customer_id}`

### Credit Gaps

- `POST /customers/{customer_id}/credit-gaps`
- `GET /customers/{customer_id}/credit-gaps`
- `PATCH /credit-gaps/{gap_id}/resolve`
- `DELETE /credit-gaps/{gap_id}`

### Credit Profile

- `GET /customers/{customer_id}/credit-profile`

### Offers

- `POST /customers/{customer_id}/offers`
- `GET /customers/{customer_id}/offers`
- `PATCH /offers/{offer_id}/status`
- `DELETE /offers/{offer_id}`

### EMI Calculator

- `POST /emi/calculate`

---

## Run Locally

```bash
pip install fastapi uvicorn sqlalchemy pydantic python-dotenv

uvicorn main:app --reload
```

Open:

```
http://127.0.0.1:8000/docs
```

to access Swagger UI.

---

## Database Tables

- customers
- credit_gaps
- offers