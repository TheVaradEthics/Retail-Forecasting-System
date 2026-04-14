# 🛍️ Retail Forecasting & Inventory Optimization System

A full-stack data science + web application that predicts product demand and generates intelligent inventory replenishment recommendations.

---

## 🚀 Features

### 📊 Forecasting

* Predict future sales using Machine Learning (Random Forest)
* Multi-store & multi-item support
* Time-series feature engineering (lags, rolling stats)

### 📦 Inventory Optimization

* Safety Stock calculation
* Reorder Point estimation
* EOQ (Economic Order Quantity)
* Demand variability handling

### 🌐 Full Stack System

* **Backend:** FastAPI
* **Frontend:** React (Vite)
* **ML:** Scikit-learn
* **Data:** Pandas

---

## 🧠 System Workflow

1. Generate synthetic retail dataset
2. Clean & preprocess data
3. Create time-series features
4. Train ML model
5. Generate forecasts
6. Compute inventory recommendations

---

## 📁 Project Structure

```
Retail-Forecasting-System/
│
├── backend/
│   ├── app/
│   │   └── main.py
│   ├── src/
│   │   ├── data_generator.py
│   │   ├── data_loader.py
│   │   ├── preprocess.py
│   │   ├── features.py
│   │   ├── model.py
│   │   ├── pipeline.py
│   │   └── inventory.py
│   ├── data/
│   ├── models/
│   ├── outputs/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   └── App.jsx
│   ├── index.html
│   └── package.json
│
├── README.md
└── .gitignore
```

---

## ⚙️ Setup Instructions

### 1️⃣ Clone Repository

```bash
git clone https://github.com/your-username/retail-forecasting-system.git
cd retail-forecasting-system
```

---

## 🖥️ Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate  # Mac/Linux

pip install -r requirements.txt
```

### ▶️ Run Backend

```bash
uvicorn app.main:app --reload
```

Open:

```
http://127.0.0.1:8000/docs
```

---

## 💻 Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open:

```
http://localhost:5173
```

---

## 🔌 API Endpoints

| Endpoint             | Method | Description              |
| -------------------- | ------ | ------------------------ |
| `/generate-data`     | POST   | Generate dataset         |
| `/train`             | POST   | Train model              |
| `/forecast`          | POST   | Get predictions          |
| `/replenishment`     | POST   | Inventory recommendation |
| `/run-full-pipeline` | POST   | Run full system          |
| `/catalog`           | GET    | Available store/item IDs |

---

## 📦 Example Forecast Request

```json
{
  "store_id": "S001",
  "item_id": "I001",
  "horizon_days": 7
}
```

---

## 📦 Example Replenishment Request

```json
{
  "store_id": "S001",
  "item_id": "I001",
  "current_stock": 120,
  "lead_time_days": 7,
  "service_level": 0.95,
  "ordering_cost": 500,
  "unit_cost": 100,
  "holding_cost_rate": 0.2,
  "horizon_days": 7
}
```

---

## 🎯 Tech Stack

* FastAPI
* React + Vite
* Pandas
* Scikit-learn
* NumPy

---

## 🧪 Future Improvements

* 📈 Interactive charts (Chart.js / Recharts)
* 🤖 Advanced ML models (LSTM, XGBoost)
* ☁️ Deployment (Docker + AWS)
* 📊 Real dataset integration

---

## 👨‍💻 Author

Developed by **Varad Payghan**

---

## ⭐ Support

If you like this project, give it a ⭐ on GitHub!
