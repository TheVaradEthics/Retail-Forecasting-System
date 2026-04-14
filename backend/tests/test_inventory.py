from src.inventory import compute_inventory_policy
import pandas as pd


def test_inventory_policy_returns_positive_values():
    forecast_df = pd.DataFrame({'forecast_qty_sold': [10, 12, 11, 15, 13, 14, 12]})
    result = compute_inventory_policy(
        forecast_df=forecast_df,
        residual_std=2.5,
        on_hand=20,
        lead_time_days=3,
        annual_demand=4000,
        ordering_cost=150,
        unit_cost=50,
        holding_cost_rate=0.2,
    )
    assert result['reorder_point'] > 0
    assert result['eoq'] > 0
