# StockFlow Rwanda – Demand & Revenue Prediction API

A lightweight **FastAPI** microservice built for **StockFlow Rwanda** (Smart Retail Inventory Management and Demand Forecasting System). It processes historical daily sales data using **Pandas** and **Scikit-learn** (`Ridge` regression with temporal and lag features) to forecast future product demand in units and projected revenue.

## Architecture Overview

This microservice acts as an isolated prediction engine called by the main **Spring Boot REST API**:

```
[Mobile / Web App]
        │
        ▼
[Spring Boot Backend] ── POST /predict (JSON history) ──► [FastAPI Prediction API]
        │                                                          │
        ▼                                                          ▼
  [PostgreSQL] ◄─────────── Save DemandForecast ─────────── [Pandas + Scikit-learn]

```

* **Framework:** FastAPI + Uvicorn

* **Validation:** Pydantic v2

* **Data Processing & ML:** Pandas, NumPy, Scikit-learn (`Ridge`)

* **Containerization:** Docker (`python:3.11-slim`)

## Project Structure

```
StockFlow-PredictionAPI/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI application and endpoints (/health, /predict)
│   ├── predictor.py     # Time-series cleaning, feature engineering, and forecasting logic
│   └── schemas.py       # Pydantic request and response models
├── notebooks/
│   └── demand_forecast_experiments.ipynb  # Exploratory analysis and model evaluation
├── Dockerfile
├── requirements.txt
├── .dockerignore
├── .gitignore
└── README.md

```

## API Endpoints

### 1. Health Check

* **GET** `/health`

* **Response (`200 OK`):**

```
{
  "status": "ok"
}

```

### 2. Generate Demand & Revenue Forecast

* **POST** `/predict`

* **Request Body:**

```
{
  "product_id": 1,
  "horizon_days": 7,
  "unit_price": 1500.0,
  "history": [
    { "date": "2026-11-25", "quantity_sold": 10, "revenue": 15000.0 },
    { "date": "2026-11-26", "quantity_sold": 12, "revenue": 18000.0 },
    { "date": "2026-11-27", "quantity_sold": 9, "revenue": 13500.0 },
    { "date": "2026-11-28", "quantity_sold": 14, "revenue": 21000.0 },
    { "date": "2026-11-29", "quantity_sold": 11, "revenue": 16500.0 },
    { "date": "2026-11-30", "quantity_sold": 15, "revenue": 22500.0 }
  ]
}

```

* **Response (`200 OK`):**

```
{
  "product_id": 1,
  "horizon_days": 7,
  "predicted_quantity": 86,
  "predicted_revenue": 129000.0,
  "confidence": 0.72,
  "predictions": [
    {
      "date": "2026-12-01",
      "predicted_quantity": 12,
      "predicted_revenue": 18000.0
    }
  ]
}

```

## Running Locally (Without Docker)

### 1. Clone the repository

```
git clone https://github.com/Januario-Henrique/StockFlow-PredictionAPI.git
cd StockFlow-PredictionAPI

```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1

```

**Linux / macOS:**

```
python3 -m venv .venv
source .venv/bin/activate

```

### 3. Install dependencies

```
pip install -r requirements.txt

```

### 4. Start the development server

```
uvicorn app.main:app --reload --port 8000

```

Once running, open the interactive Swagger UI in your browser:

* **Swagger Docs:** `http://127.0.0.1:8000/docs`

* **Health Check:** `http://127.0.0.1:8000/health`

## Running with Docker

### 1. Build the Docker image

```
docker build -t stockflow-prediction-api .

```

### 2. Run the container

```
docker run -p 8000:8000 stockflow-prediction-api

```

The API will be accessible at `http://localhost:8000`.

## 