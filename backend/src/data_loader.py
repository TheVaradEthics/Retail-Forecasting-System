import pandas as pd


def load_data(path: str) -> pd.DataFrame:
    """
    Load retail dataset and validate required columns.
    """

    df = pd.read_csv(path)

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
        "unit_cost",
        "holding_cost_rate",
        "ordering_cost",
    ]

    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    return df