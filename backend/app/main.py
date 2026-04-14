import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src.data_generator import generate_synthetic_retail_data
from src.data_loader import load_data
from src.preprocess import clean_data
from src.features import create_features
from src.model import train_forecasting_model
from src.pipeline import generate_forecasts, inventory_pipeline
from src.inventory import calculate_inventory_metrics

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "retail_sales_data.csv")
MODEL_PATH = os.path.join(BASE_DIR, "models", "forecast_model.pkl")
FEATURES_PATH = os.path.join(BASE_DIR, "models", "feature_columns.pkl")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

app = FastAPI(title="Retail Forecasting System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================
# Schemas
# =========================
class ForecastInput(BaseModel):
    store_id: str
    item_id: str
    horizon_days: int = 7


class ReplenishmentInput(BaseModel):
    store_id: str
    item_id: str
    current_stock: float
    lead_time_days: int = 7
    service_level: float = 0.95
    ordering_cost: float = 500
    unit_cost: float = 100
    holding_cost_rate: float = 0.2
    horizon_days: int = 7


# =========================
# Root
# =========================
@app.get("/")
def root():
    return {"message": "Retail Forecasting API Running", "docs": "/docs"}


# =========================
# Pipeline Status
# =========================
@app.get("/pipeline-status")
def pipeline_status():
    return {
        "data_exists": os.path.exists(DATA_PATH),
        "model_exists": os.path.exists(MODEL_PATH),
        "features_exists": os.path.exists(FEATURES_PATH),
        "outputs_exists": os.path.exists(OUTPUT_DIR),
    }


# =========================
# Generate Data
# =========================
@app.post("/generate-data")
def generate_data():
    try:
        df = generate_synthetic_retail_data(output_path=DATA_PATH)
        return {"message": "Data generated", "rows": len(df)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =========================
# Train Model
# =========================
@app.post("/train")
def train():
    try:
        if not os.path.exists(DATA_PATH):
            raise HTTPException(status_code=400, detail="Run /generate-data first")

        df = load_data(DATA_PATH)
        df = clean_data(df)
        featured = create_features(df)

        if featured.empty:
            raise HTTPException(status_code=400, detail="No data after feature engineering")

        model_info = train_forecasting_model(featured)

        return {"message": "Model trained", **model_info}

    except Exception as e:
        print("TRAIN ERROR:", e)
        raise HTTPException(status_code=500, detail=str(e))


# =========================
# Forecast
# =========================
@app.post("/forecast")
def forecast(payload: ForecastInput):
    try:
        if not os.path.exists(MODEL_PATH):
            raise HTTPException(status_code=400, detail="Train model first")

        all_forecasts = generate_forecasts(payload.horizon_days)

        # Clean strings
        requested_store = str(payload.store_id).strip()
        requested_item = str(payload.item_id).strip()

        all_forecasts["store_id"] = all_forecasts["store_id"].astype(str).str.strip()
        all_forecasts["item_id"] = all_forecasts["item_id"].astype(str).str.strip()

        result = all_forecasts[
            (all_forecasts["store_id"] == requested_store) &
            (all_forecasts["item_id"] == requested_item)
        ].sort_values("date")

        if result.empty:
            return {
                "message": "No forecast found",
                "available_store_ids": sorted(all_forecasts["store_id"].unique().tolist()),
                "available_item_ids": sorted(all_forecasts["item_id"].unique().tolist()),
            }

        return {
            "store_id": requested_store,
            "item_id": requested_item,
            "forecast": result.to_dict(orient="records"),
        }

    except Exception as e:
        print("FORECAST ERROR:", e)
        raise HTTPException(status_code=500, detail=str(e))


# =========================
# Replenishment
# =========================
@app.post("/replenishment")
def replenishment(payload: ReplenishmentInput):
    try:
        forecast_response = forecast(
            ForecastInput(
                store_id=payload.store_id,
                item_id=payload.item_id,
                horizon_days=payload.horizon_days,
            )
        )

        if "forecast" not in forecast_response:
            raise HTTPException(status_code=400, detail="Forecast failed")

        forecast_values = [row["forecast_qty"] for row in forecast_response["forecast"]]

        metrics = calculate_inventory_metrics(
            forecast_values=forecast_values,
            current_stock=payload.current_stock,
            lead_time_days=payload.lead_time_days,
            service_level=payload.service_level,
            ordering_cost=payload.ordering_cost,
            unit_cost=payload.unit_cost,
            holding_cost_rate=payload.holding_cost_rate,
        )

        return {"store_id": payload.store_id, "item_id": payload.item_id, **metrics}

    except Exception as e:
        print("REPLENISHMENT ERROR:", e)
        raise HTTPException(status_code=500, detail=str(e))


# =========================
# Full Pipeline
# =========================
@app.post("/run-full-pipeline")
def run_pipeline():
    try:
        if not os.path.exists(DATA_PATH):
            generate_synthetic_retail_data(DATA_PATH)

        df = load_data(DATA_PATH)
        df = clean_data(df)
        featured = create_features(df)

        train_forecasting_model(featured)

        forecast_df = generate_forecasts(7)
        inventory_df = inventory_pipeline(7)

        return {
            "message": "Pipeline complete",
            "forecast_rows": len(forecast_df),
            "inventory_rows": len(inventory_df),
        }

    except Exception as e:
        print("PIPELINE ERROR:", e)
        raise HTTPException(status_code=500, detail=str(e))


# =========================
# Catalog (for frontend dropdown)
# =========================
@app.get("/catalog")
def catalog():
    df = load_data(DATA_PATH)
    df = clean_data(df)

    return {
        "store_ids": sorted(df["store_id"].astype(str).unique().tolist()),
        "item_ids": sorted(df["item_id"].astype(str).unique().tolist()),
    }

