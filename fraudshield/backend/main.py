# backend/main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
import os
from utils import compute_fraud_score, decision_from_score
import time
from typing import Optional, List
from fastapi.middleware.cors import CORSMiddleware

MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.pkl")

class UserEvent(BaseModel):
    user_id: str
    searches_per_hour: int
    days_since_last_booking: float
    device_changes: int
    ip_region_mismatch: int  # 0/1
    avg_booking_value: float
    chargeback_history: int  # 0/1
    timestamp: Optional[float] = None

app = FastAPI(title="FraudShield API")

@app.on_event("startup")
def load_model():
    global model
    if not os.path.exists(MODEL_PATH):
        raise RuntimeError("model.pkl not found. Run train_model.py first.")
    model = joblib.load(MODEL_PATH)
    print("Loaded model from", MODEL_PATH)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

EVENT_LOGS = []
ALERTS = []

@app.post("/predict")
def predict(event: UserEvent):
    x = [
        event.searches_per_hour,
        event.days_since_last_booking,
        event.device_changes,
        event.ip_region_mismatch,
        event.avg_booking_value,
        event.chargeback_history,
    ]
    proba = float(model.predict_proba([x])[0][1])
    score = compute_fraud_score(proba)
    decision = decision_from_score(score)
    rec = {
        "user_id": event.user_id,
        "score": score,
        "probability": proba,
        "decision": decision,
        "reason": _explain(event, proba),
        "timestamp": event.timestamp or time.time()
    }
    EVENT_LOGS.append(rec)
    if decision in ("LIMIT", "BLOCK"):
        ALERTS.append(rec)
    return rec

def _explain(event, proba):
    reasons = []
    if event.ip_region_mismatch:
        reasons.append("IP/region mismatch")
    if event.device_changes > 2:
        reasons.append("Multiple device changes")
    if event.searches_per_hour > 8:
        reasons.append("Very high search rate")
    if event.chargeback_history:
        reasons.append("Previous chargeback history")
    if not reasons:
        reasons = ["anomalous pattern"]
    return "; ".join(reasons)

@app.get("/events", response_model=List[dict])
def events(limit: int = 50):
    return list(reversed(EVENT_LOGS[-limit:]))

@app.get("/alerts", response_model=List[dict])
def alerts(limit: int = 50):
    return list(reversed(ALERTS[-limit:]))
