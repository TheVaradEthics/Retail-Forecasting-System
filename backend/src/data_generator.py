import os
import numpy as np
import pandas as pd


def generate_synthetic_retail_data(output_path: str, days: int = 365):
    np.random.seed(42)

    stores = ["S001", "S002", "S003"]
    items = ["I001", "I002", "I003", "I004", "I005"]
    categories = {
        "I001": "Beverages",
        "I002": "Snacks",
        "I003": "Dairy",
        "I004": "Grocery",
        "I005": "Personal Care",
    }

    rows = []
    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=days)

    for store in stores:
        for item in items:
            base_demand = np.random.randint(15, 60)
            price = np.random.randint(50, 300)
            stock = np.random.randint(150, 400)
            lead_time = np.random.randint(3, 10)

            for i, date in enumerate(dates):
                weekly = 1.0 + 0.15 * np.sin(2 * np.pi * (date.dayofweek / 7))
                yearly = 1.0 + 0.10 * np.sin(2 * np.pi * (i / 365))
                promo = np.random.choice([0, 1], p=[0.85, 0.15])
                discount_pct = np.random.choice([0, 5, 10, 15, 20], p=[0.7, 0.1, 0.1, 0.05, 0.05])

                demand = base_demand * weekly * yearly
                if promo:
                    demand *= 1.15 + (discount_pct / 100)

                qty_sold = max(0, int(np.random.normal(demand, 5)))
                stock = max(0, stock - qty_sold)

                if stock < 40:
                    stock += np.random.randint(120, 250)

                rows.append({
                    "store_id": store,
                    "item_id": item,
                    "date": date,
                    "category": categories[item],
                    "qty_sold": qty_sold,
                    "price": price,
                    "on_promo": promo,
                    "discount_pct": discount_pct,
                    "stock_on_hand": stock,
                    "lead_time_days": lead_time,
                    "ordering_cost": 500,
                    "unit_cost": round(price * 0.65, 2),
                    "holding_cost_rate": 0.20,
                })

    df = pd.DataFrame(rows)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    return df