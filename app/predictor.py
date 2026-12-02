from datetime import timedelta
from typing import List, Optional
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from app.schemas import DailyForecastPoint, HistoryPoint, PredictResponse


def _forecast_series(
    df: pd.DataFrame, target_col: str, horizon_days: int
) -> tuple[List[float], float]:
    """Forecasts a daily continuous series using Ridge regression with simple fallback."""
    if len(df) < 5:
        avg = max(0.0, float(df[target_col].mean()))
        return [avg] * horizon_days, 0.45

    work_df = df[["date", target_col]].copy()
    work_df["day_of_week"] = work_df["date"].dt.dayofweek
    work_df["lag_1"] = work_df[target_col].shift(1)
    work_df["rolling_3"] = work_df[target_col].shift(1).rolling(3).mean()

    train_df = work_df.dropna().copy()
    features = ["day_of_week", "lag_1", "rolling_3"]

    if train_df.empty:
        avg = max(0.0, float(work_df[target_col].mean()))
        return [avg] * horizon_days, 0.45

    model = Ridge(alpha=1.0)
    model.fit(train_df[features], train_df[target_col])

    series = list(work_df[target_col].astype(float))
    current_date = work_df["date"].max()
    forecasts: List[float] = []

    for _ in range(horizon_days):
        current_date = current_date + timedelta(days=1)
        x_next = pd.DataFrame(
            [
                {
                    "day_of_week": current_date.dayofweek,
                    "lag_1": series[-1],
                    "rolling_3": float(np.mean(series[-3:])),
                }
            ]
        )
        pred_val = max(0.0, float(model.predict(x_next)[0]))
        forecasts.append(pred_val)
        series.append(pred_val)

    r2 = float(model.score(train_df[features], train_df[target_col])) if len(train_df) > 1 else 0.5
    confidence = round(max(0.3, min(0.95, 0.5 + (r2 * 0.4))), 2)
    return forecasts, confidence


def generate_forecast(
    product_id: int,
    horizon_days: int,
    history: List[HistoryPoint],
    unit_price: Optional[float] = None,
) -> PredictResponse:
    if not history:
        return PredictResponse(
            product_id=product_id,
            horizon_days=horizon_days,
            predicted_quantity=0,
            predicted_revenue=0.0,
            confidence=0.2,
            predictions=[],
        )

    rows = []
    for item in history:
        item_revenue = (
            float(item.revenue)
            if item.revenue is not None
            else float(item.quantity_sold) * float(unit_price or 0.0)
        )
        rows.append(
            {
                "date": item.date,
                "quantity_sold": int(item.quantity_sold),
                "revenue": item_revenue,
            }
        )

    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"])
    df = (
        df.groupby("date", as_index=False)
        .agg({"quantity_sold": "sum", "revenue": "sum"})
        .sort_values("date")
    )

    full_dates = pd.date_range(start=df["date"].min(), end=df["date"].max(), freq="D")
    df = (
        df.set_index("date")
        .reindex(full_dates, fill_value=0)
        .rename_axis("date")
        .reset_index()
    )

    qty_preds, qty_conf = _forecast_series(df, "quantity_sold", horizon_days)

    has_explicit_revenue = any(h.revenue is not None for h in history)
    if has_explicit_revenue:
        rev_preds, rev_conf = _forecast_series(df, "revenue", horizon_days)
        confidence = round(min(qty_conf, rev_conf), 2)
    else:
        effective_price = float(unit_price or 0.0)
        rev_preds = [round(q, 0) * effective_price for q in qty_preds]
        confidence = qty_conf

    last_date = df["date"].max().date()
    daily_points: List[DailyForecastPoint] = []
    total_qty = 0
    total_rev = 0.0

    for i in range(horizon_days):
        forecast_day = last_date + timedelta(days=i + 1)
        qty_int = int(round(qty_preds[i]))
        rev_val = round(float(rev_preds[i]), 2)

        daily_points.append(
            DailyForecastPoint(
                date=forecast_day,
                predicted_quantity=qty_int,
                predicted_revenue=rev_val,
            )
        )
        total_qty += qty_int
        total_rev += rev_val

    return PredictResponse(
        product_id=product_id,
        horizon_days=horizon_days,
        predicted_quantity=total_qty,
        predicted_revenue=round(total_rev, 2),
        confidence=confidence,
        predictions=daily_points,
    )