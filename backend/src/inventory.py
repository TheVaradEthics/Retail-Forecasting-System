import math
from typing import List, Dict

try:
    from statistics import NormalDist
except ImportError:
    NormalDist = None


def get_z_value(service_level: float) -> float:
    """
    Convert service level to z-score.
    Example:
    0.90 -> ~1.28
    0.95 -> ~1.645
    0.99 -> ~2.33
    """
    if service_level <= 0 or service_level >= 1:
        return 1.65

    if NormalDist is not None:
        return NormalDist().inv_cdf(service_level)

    # fallback values
    if service_level >= 0.99:
        return 2.33
    elif service_level >= 0.98:
        return 2.05
    elif service_level >= 0.97:
        return 1.88
    elif service_level >= 0.95:
        return 1.65
    elif service_level >= 0.90:
        return 1.28
    return 1.0


def calculate_inventory_metrics(
    forecast_values: List[float],
    current_stock: float,
    lead_time_days: int = 7,
    service_level: float = 0.95,
    ordering_cost: float = 500,
    unit_cost: float = 100,
    holding_cost_rate: float = 0.2,
) -> Dict[str, float]:
    """
    Calculate:
    - lead time demand
    - safety stock
    - reorder point
    - EOQ
    - recommended order quantity
    """

    if not forecast_values:
        forecast_values = [0.0]

    clean_forecast = [max(0.0, float(x)) for x in forecast_values]

    avg_daily_demand = sum(clean_forecast) / len(clean_forecast)

    if len(clean_forecast) > 1:
        variance = sum((x - avg_daily_demand) ** 2 for x in clean_forecast) / len(clean_forecast)
        forecast_std = math.sqrt(variance)
    else:
        forecast_std = 0.0

    lead_time_demand = avg_daily_demand * lead_time_days

    z = get_z_value(service_level)
    safety_stock = z * forecast_std * math.sqrt(max(1, lead_time_days))

    reorder_point = lead_time_demand + safety_stock

    annual_demand = avg_daily_demand * 365
    holding_cost_per_unit = unit_cost * holding_cost_rate

    if holding_cost_per_unit > 0 and annual_demand > 0:
        eoq = math.sqrt((2 * annual_demand * ordering_cost) / holding_cost_per_unit)
    else:
        eoq = lead_time_demand

    recommended_order_qty = max(0.0, max(eoq, reorder_point - current_stock))

    return {
        "avg_daily_demand": round(avg_daily_demand, 2),
        "forecast_std": round(forecast_std, 2),
        "lead_time_demand": round(lead_time_demand, 2),
        "safety_stock": round(safety_stock, 2),
        "reorder_point": round(reorder_point, 2),
        "eoq": round(eoq, 2),
        "recommended_order_qty": round(recommended_order_qty, 2),
    }