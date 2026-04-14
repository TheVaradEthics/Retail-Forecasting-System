# Retail Sales Forecasting & Inventory Optimization System — Backend

This backend package contains a beginner-friendly but industry-style implementation of a retail forecasting and replenishment system.

## What is included
- Synthetic retail sales dataset generator
- Data validation and preprocessing pipeline
- Time-series style lag and rolling features
- Random Forest forecasting model
- Recursive multi-day forecasting
- Inventory optimization using Safety Stock, Reorder Point, and EOQ
- FastAPI endpoints for training, forecasting, and replenishment
- CSV outputs and plot exports

## Quick Start

### Windows
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m src.data_generator
python main.py
uvicorn app.main:app --reload
```

### Mac/Linux
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m src.data_generator
python main.py
uvicorn app.main:app --reload
```

## API Endpoints
- `POST /generate-data`
- `POST /train`
- `POST /forecast`
- `POST /replenishment`
- `POST /run-full-pipeline`
