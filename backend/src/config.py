from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_RAW_DIR = BASE_DIR / 'data' / 'raw'
DATA_PROCESSED_DIR = BASE_DIR / 'data' / 'processed'
MODELS_DIR = BASE_DIR / 'models'
OUTPUTS_DIR = BASE_DIR / 'outputs'
PLOTS_DIR = OUTPUTS_DIR / 'plots'
REPORTS_DIR = OUTPUTS_DIR / 'reports'

RAW_DATA_PATH = DATA_RAW_DIR / 'retail_sales_timeseries.csv'
PROCESSED_DATA_PATH = DATA_PROCESSED_DIR / 'retail_sales_features.csv'
MODEL_PATH = MODELS_DIR / 'sales_forecast_model.pkl'
METRICS_PATH = REPORTS_DIR / 'metrics.json'
FORECAST_PATH = OUTPUTS_DIR / 'forecast_results.csv'
INVENTORY_PATH = OUTPUTS_DIR / 'inventory_recommendations.csv'

for path in [DATA_RAW_DIR, DATA_PROCESSED_DIR, MODELS_DIR, OUTPUTS_DIR, PLOTS_DIR, REPORTS_DIR]:
    path.mkdir(parents=True, exist_ok=True)
