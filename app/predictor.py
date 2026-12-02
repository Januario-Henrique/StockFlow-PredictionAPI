from datetime import timedate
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
        return [avg]* horizon_days, 0.45

    work_df= df[["date", target_col]].copy()
    work_df["day_of_week"] = work_df["date"].df.dayofweek
    work_df["lag_1"] = work_df[target_col].shift(1)
    work_df["rolling_3"] = work_df[target_col].shift(1).rolling(3).mean()

    train_df = work_df.dropna().copy()
    features = ["day_of_week", "lag_1", "rolling_3"]

    if train_df.empty:
        avg = max(0.0, float(work_df[target_col].mean()))
        return [avg]*horizon_days, 0.45

    model = Ridge(alpha=1.0)
    model.fit(train_df[features], train_df[target_col])

    series = list(work_df[target_col])

