from fastapi import FastAPI
from app.predictor import generate_forecast
from app.schemas import PredictRequest, PredictResponse

app = FastAPI(
    title = "StockFlow Rwanda Prediction API",
    version = "1.0.0",
)

@app.get("/health")
def health_cheack():
    return {"status": "ok"}

@app.post("/predict", response_model= PredictResponse)
def predict(payload: PredictRequest):
    return generate_forecast(
        product_id=payload.product_id,
        horizon_days= payload.horizon_days,
        history=payload.history,
        unit_price=payload.unit_price,
    )