import os
import joblib
import pandas as pd
import numpy as np

from src.data_loader import load_data
from src.preprocess import clean_data
from src.features import create_features
from src.inventory import calculate_inventory_metrics

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "retail_sales_data.csv")
MODEL_PATH = os.path.join(BASE_DIR, "models", "forecast_model.pkl")
FEATURES_PATH = os.path.join(BASE_DIR, "models", "feature_columns.pkl")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")


def _encode_for_model(X: pd.DataFrame) -> pd.DataFrame:
    X = X.copy()

    for col in ["store_id", "item_id"]:
        if col in X.columns:
            X[col] = X[col].astype("category").cat.codes

    for col in X.columns:
        if X[col].dtype == "object" or str(X[col].dtype).startswith("category"):
            X[col] = X[col].astype("category").cat.codes
        else:
            X[col] = pd.to_numeric(X[col], errors="coerce")

    if "rolling_std_7" in X.columns:
        X["rolling_std_7"] = X["rolling_std_7"].fillna(0)
    if "rolling_std_14" in X.columns:
        X["rolling_std_14"] = X["rolling_std_14"].fillna(0)

    return X


def generate_forecasts(horizon_days: int = 7) -> pd.DataFrame:
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(f"Dataset not found at {DATA_PATH}")

    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model not found at {MODEL_PATH}")

    if not os.path.exists(FEATURES_PATH):
        raise FileNotFoundError(f"Feature file not found at {FEATURES_PATH}")

    df = load_data(DATA_PATH)
    df = clean_data(df)
    featured = create_features(df).reset_index(drop=True)

    missing_identity = [c for c in ["store_id", "item_id"] if c not in featured.columns]
    if missing_identity:
        raise ValueError(f"Missing identity columns in featured data: {missing_identity}")

    model = joblib.load(MODEL_PATH)
    feature_columns = joblib.load(FEATURES_PATH)

    forecasts = []

    for (store_id, item_id), group in featured.groupby(["store_id", "item_id"]):
        group = group.sort_values("date").copy()

        if group.empty:
            continue

        history = group.copy()
        last_row = history.iloc[-1:].copy()

        for _ in range(horizon_days):
            future_date = pd.to_datetime(last_row["date"].iloc[0]) + pd.Timedelta(days=1)

            new_row = last_row.copy()
            new_row["date"] = future_date

            new_row["day_of_week"] = future_date.dayofweek
            new_row["day_of_month"] = future_date.day
            new_row["month"] = future_date.month
            new_row["week_of_year"] = int(future_date.isocalendar().week)

            # Build model input
            X_future = new_row[feature_columns].copy()
            X_future = _encode_for_model(X_future)

            # Final NaN safety
            X_future = X_future.fillna(0)

            pred = float(model.predict(X_future)[0])
            pred = max(0.0, pred)

            forecasts.append(
                {
                    "store_id": store_id,
                    "item_id": item_id,
                    "date": future_date,
                    "forecast_qty": round(pred, 2),
                }
            )

            # Append predicted row to rolling history
            appended = new_row.copy()
            appended["qty_sold"] = pred
            history = pd.concat([history, appended], ignore_index=True).sort_values("date").reset_index(drop=True)

            # Recompute lag features from updated history tail
            tail = history.tail(15).copy()
            tail = tail.sort_values("date").reset_index(drop=True)

            new_row["lag_1"] = float(tail["qty_sold"].iloc[-1]) if len(tail) >= 1 else 0.0
            new_row["lag_7"] = float(tail["qty_sold"].iloc[-7]) if len(tail) >= 7 else new_row["lag_1"].iloc[0]
            new_row["lag_14"] = float(tail["qty_sold"].iloc[-14]) if len(tail) >= 14 else new_row["lag_7"].iloc[0]

            last_7 = tail["qty_sold"].tail(7)
            last_14 = tail["qty_sold"].tail(14)

            new_row["rolling_mean_7"] = float(last_7.mean()) if not last_7.empty else 0.0
            new_row["rolling_std_7"] = float(last_7.std(ddof=0)) if len(last_7) > 1 else 0.0
            new_row["rolling_mean_14"] = float(last_14.mean()) if not last_14.empty else 0.0
            new_row["rolling_std_14"] = float(last_14.std(ddof=0)) if len(last_14) > 1 else 0.0

            last_row = new_row.copy()

    forecast_df = pd.DataFrame(forecasts)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    forecast_df.to_csv(os.path.join(OUTPUT_DIR, "forecast_output.csv"), index=False)
    return forecast_df


def inventory_pipeline(horizon_days: int = 7) -> pd.DataFrame:
    forecast_df = generate_forecasts(horizon_days=horizon_days)

    raw_df = load_data(DATA_PATH)
    raw_df = clean_data(raw_df)

    inventory_rows = []

    for (store_id, item_id), group in forecast_df.groupby(["store_id", "item_id"]):
        item_forecast = group.sort_values("date")

        latest_raw = raw_df[
            (raw_df["store_id"].astype(str) == str(store_id)) &
            (raw_df["item_id"].astype(str) == str(item_id))
        ].sort_values("date")

        if latest_raw.empty:
            continue

        latest = latest_raw.iloc[-1]

        metrics = calculate_inventory_metrics(
            forecast_values=item_forecast["forecast_qty"].tolist(),
            current_stock=float(latest["stock_on_hand"]),
            lead_time_days=int(latest.get("lead_time_days", 7)),
            service_level=0.95,
            ordering_cost=float(latest.get("ordering_cost", 500)),
            unit_cost=float(latest.get("unit_cost", 100)),
            holding_cost_rate=float(latest.get("holding_cost_rate", 0.2)),
        )

        inventory_rows.append(
            {
                "store_id": store_id,
                "item_id": item_id,
                "current_stock": float(latest["stock_on_hand"]),
                **metrics,
            }
        )

    inventory_df = pd.DataFrame(inventory_rows)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    inventory_df.to_csv(os.path.join(OUTPUT_DIR, "inventory_recommendations.csv"), index=False)
    return inventory_df