import pandas as pd


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df.columns = [col.strip() for col in df.columns]

    # Compatibility alias
    if "lead_time_days" in df.columns and "lead_time_days" not in df.columns:
        df["lead_time_days"] = df["lead_time_days"]

    required_columns = [
        "store_id",
        "item_id",
        "date",
        "qty_sold",
        "price",
        "on_promo",
        "discount_pct",
        "stock_on_hand",
        "lead_time_days",
        "ordering_cost",
        "unit_cost",
        "holding_cost_rate",
    ]

    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["qty_sold"] = pd.to_numeric(df["qty_sold"], errors="coerce")
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["discount_pct"] = pd.to_numeric(df["discount_pct"], errors="coerce")
    df["stock_on_hand"] = pd.to_numeric(df["stock_on_hand"], errors="coerce")
    df["lead_time_days"] = pd.to_numeric(df["lead_time_days"], errors="coerce")
    df["ordering_cost"] = pd.to_numeric(df["ordering_cost"], errors="coerce")
    df["unit_cost"] = pd.to_numeric(df["unit_cost"], errors="coerce")
    df["holding_cost_rate"] = pd.to_numeric(df["holding_cost_rate"], errors="coerce")

    df["on_promo"] = df["on_promo"].fillna(0).astype(int)

    df = df.dropna(subset=["store_id", "item_id", "date", "qty_sold"])
    df = df[df["qty_sold"] >= 0].reset_index(drop=True)

    return df