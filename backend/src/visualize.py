from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd

from .config import PLOTS_DIR

plt.switch_backend('Agg')


def plot_sales_trend(df: pd.DataFrame) -> str:
    daily = df.groupby('date', as_index=False)['qty_sold'].sum()
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(daily['date'], daily['qty_sold'])
    ax.set_title('Daily Total Sales Trend')
    ax.set_xlabel('Date')
    ax.set_ylabel('Units Sold')
    ax.grid(alpha=0.3)
    output = PLOTS_DIR / 'daily_sales_trend.png'
    fig.tight_layout()
    fig.savefig(output)
    plt.close(fig)
    return str(output)


def plot_category_sales(df: pd.DataFrame) -> str:
    category_sales = df.groupby('category', as_index=False)['qty_sold'].sum().sort_values('qty_sold', ascending=False)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(category_sales['category'], category_sales['qty_sold'])
    ax.set_title('Category-wise Sales')
    ax.set_xlabel('Category')
    ax.set_ylabel('Units Sold')
    output = PLOTS_DIR / 'category_sales.png'
    fig.tight_layout()
    fig.savefig(output)
    plt.close(fig)
    return str(output)


def plot_forecast(history_df: pd.DataFrame, forecast_df: pd.DataFrame, store_id: str, item_id: str) -> str:
    subset = history_df[(history_df['store_id'] == store_id) & (history_df['item_id'] == item_id)].sort_values('date').tail(90)
    future = forecast_df[(forecast_df['store_id'] == store_id) & (forecast_df['item_id'] == item_id)].sort_values('date')

    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(subset['date'], subset['qty_sold'], label='Historical Sales')
    ax.plot(future['date'], future['forecast_qty_sold'], label='Forecast')
    ax.set_title(f'Forecast: {store_id} - {item_id}')
    ax.set_xlabel('Date')
    ax.set_ylabel('Units Sold')
    ax.legend()
    ax.grid(alpha=0.3)
    output = PLOTS_DIR / f'forecast_{store_id}_{item_id}.png'
    fig.tight_layout()
    fig.savefig(output)
    plt.close(fig)
    return str(output)
