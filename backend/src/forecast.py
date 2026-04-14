from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .features import LAG_VALUES, ROLL_WINDOWS


@dataclass
class ForecastRequest:
    store_id: str
    item_id: str
    horizon_days: int = 14


def _next_feature_row(history: pd.DataFrame) -> pd.DataFrame:
    recent = history.copy().sort_values('date').reset_index(drop=True)
    last_row = recent.iloc[-1].copy()
    next_date = last_row['date'] + pd.Timedelta(days=1)

    values = recent['qty_sold'].tolist()
    feature_row = last_row.copy()
    feature_row['date'] = next_date
    feature_row['day_of_week'] = next_date.dayofweek
    feature_row['week_of_year'] = int(next_date.isocalendar().week)
    feature_row['month'] = next_date.month
    feature_row['quarter'] = (next_date.month - 1) // 3 + 1
    feature_row['is_weekend'] = int(next_date.dayofweek in [5, 6])
    feature_row['days_since_start'] = int((next_date - recent['date'].min()).days)

    for lag in LAG_VALUES:
        feature_row[f'lag_{lag}'] = values[-lag]

    shifted = values
    for window in ROLL_WINDOWS:
        window_values = shifted[-window:]
        feature_row[f'roll_mean_{window}'] = float(np.mean(window_values))
        feature_row[f'roll_std_{window}'] = float(np.std(window_values, ddof=1)) if len(window_values) > 1 else 0.0
        feature_row[f'roll_max_{window}'] = float(np.max(window_values))

    return feature_row.to_frame().T


def recursive_forecast(model, history_df: pd.DataFrame, feature_columns: list[str], horizon_days: int = 14) -> pd.DataFrame:
    history = history_df.sort_values('date').copy().reset_index(drop=True)
    forecasts: list[dict] = []

    for _ in range(horizon_days):
        next_row = _next_feature_row(history)
        prediction = max(0.0, float(model.predict(next_row[feature_columns])[0]))
        next_row['qty_sold'] = prediction
        history = pd.concat([history, next_row], ignore_index=True)
        forecasts.append({'date': pd.to_datetime(next_row.iloc[0]['date']), 'forecast_qty_sold': round(prediction, 2)})

    return pd.DataFrame(forecasts)
