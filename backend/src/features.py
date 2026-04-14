import pandas as pd


def create_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Validate required columns early
    required = ["store_id", "item_id", "date", "qty_sold"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns for feature engineering: {missing}")

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"]).sort_values(["store_id", "item_id", "date"]).reset_index(drop=True)

    group_cols = ["store_id", "item_id"]

    # Calendar features
    df["day_of_week"] = df["date"].dt.dayofweek
    df["day_of_month"] = df["date"].dt.day
    df["month"] = df["date"].dt.month
    df["week_of_year"] = df["date"].dt.isocalendar().week.astype(int)

    # Lag features
    df["lag_1"] = df.groupby(group_cols)["qty_sold"].shift(1)
    df["lag_7"] = df.groupby(group_cols)["qty_sold"].shift(7)
    df["lag_14"] = df.groupby(group_cols)["qty_sold"].shift(14)

    # Rolling features based on past values only
    shifted = df.groupby(group_cols)["qty_sold"].shift(1)

    df["rolling_mean_7"] = (
        shifted.groupby([df["store_id"], df["item_id"]])
        .rolling(7)
        .mean()
        .reset_index(level=[0, 1], drop=True)
    )

    df["rolling_std_7"] = (
        shifted.groupby([df["store_id"], df["item_id"]])
        .rolling(7)
        .std()
        .reset_index(level=[0, 1], drop=True)
    )

    df["rolling_mean_14"] = (
        shifted.groupby([df["store_id"], df["item_id"]])
        .rolling(14)
        .mean()
        .reset_index(level=[0, 1], drop=True)
    )

    df["rolling_std_14"] = (
        shifted.groupby([df["store_id"], df["item_id"]])
        .rolling(14)
        .std()
        .reset_index(level=[0, 1], drop=True)
    )

    # Fill std columns safely
    df["rolling_std_7"] = df["rolling_std_7"].fillna(0)
    df["rolling_std_14"] = df["rolling_std_14"].fillna(0)

    # Drop only rows that cannot support lag-based forecasting
    df = df.dropna(subset=["lag_1", "lag_7", "lag_14"]).reset_index(drop=True)

    # Final safety check
    identity_missing = [c for c in ["store_id", "item_id"] if c not in df.columns]
    if identity_missing:
        raise ValueError(f"Feature engineering dropped identifier columns: {identity_missing}")

    return df