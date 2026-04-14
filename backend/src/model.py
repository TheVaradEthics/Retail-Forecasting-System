import os
import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import train_test_split

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "models", "forecast_model.pkl")
FEATURES_PATH = os.path.join(BASE_DIR, "models", "feature_columns.pkl")


def train_forecasting_model(df: pd.DataFrame):
    df = df.copy()

    if df.empty:
        raise ValueError("Training DataFrame is empty.")

    if "qty_sold" not in df.columns:
        raise ValueError("Target column 'qty_sold' not found.")

    candidate_features = [
        "store_id",
        "item_id",
        "price",
        "on_promo",
        "discount_pct",
        "stock_on_hand",
        "lead_time_days",
        "unit_cost",
        "holding_cost_rate",
        "ordering_cost",
        "day_of_week",
        "day_of_month",
        "month",
        "week_of_year",
        "lag_1",
        "lag_7",
        "lag_14",
        "rolling_mean_7",
        "rolling_std_7",
        "rolling_mean_14",
        "rolling_std_14",
    ]

    feature_columns = [c for c in candidate_features if c in df.columns]

    if not feature_columns:
        raise ValueError("No valid feature columns found for training.")

    X = df[feature_columns].copy()
    y = df["qty_sold"].copy()

    # Encode IDs and any remaining object columns
    for col in ["store_id", "item_id"]:
        if col in X.columns:
            X[col] = X[col].astype("category").cat.codes

    for col in X.columns:
        if X[col].dtype == "object" or str(X[col].dtype).startswith("category"):
            X[col] = X[col].astype("category").cat.codes
        else:
            X[col] = pd.to_numeric(X[col], errors="coerce")

    y = pd.to_numeric(y, errors="coerce")

    if "rolling_std_7" in X.columns:
        X["rolling_std_7"] = X["rolling_std_7"].fillna(0)
    if "rolling_std_14" in X.columns:
        X["rolling_std_14"] = X["rolling_std_14"].fillna(0)

    critical_cols = [c for c in ["lag_1", "lag_7", "lag_14"] if c in X.columns]

    train_df = pd.concat([X, y.rename("qty_sold")], axis=1)

    if critical_cols:
        train_df = train_df.dropna(subset=critical_cols + ["qty_sold"])
    else:
        train_df = train_df.dropna(subset=["qty_sold"])

    if train_df.empty:
        raise ValueError(
            f"No valid rows left after preprocessing. Available columns: {list(df.columns)}"
        )

    X = train_df[feature_columns]
    y = train_df["qty_sold"]

    if len(train_df) < 20:
        raise ValueError(f"Not enough usable rows to train. Only {len(train_df)} rows remain.")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=12,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    preds = model.predict(X_test)

    mae = mean_absolute_error(y_test, preds)
    rmse = float(np.sqrt(mean_squared_error(y_test, preds)))

    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    joblib.dump(feature_columns, FEATURES_PATH)

    return {
        "feature_count": len(feature_columns),
        "train_rows": len(X_train),
        "test_rows": len(X_test),
        "mae": round(float(mae), 4),
        "rmse": round(rmse, 4),
    }