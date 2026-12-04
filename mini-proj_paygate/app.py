from fastapi import FastAPI
from decimal import Decimal

app = FastAPI()

PAYMENTS = {"pay_1": {"captured": Decimal("48000.00"), "refunded": Decimal("0")}}

REFUNDS = []
 
@app.post("/refunds")
def refund(payment_id: str, amount: Decimal):
    PAYMENTS[payment_id]["refunded"] += amount          # no idempotency, no over-refund check
    REFUNDS.append({"payment_id": payment_id, "amount": amount})
    return {"status": "processed", "count": len(REFUNDS)}
