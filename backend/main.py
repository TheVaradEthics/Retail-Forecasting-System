from __future__ import annotations

from src.pipeline import generate_forecasts, inventory_pipeline, train_pipeline


def main() -> None:
    summary = train_pipeline()
    print('Training Summary:')
    print(summary)

    forecast_df = generate_forecasts(horizon_days=14)
    print(f'Generated {len(forecast_df)} forecast rows.')

    inventory_df = inventory_pipeline(horizon_days=14)
    print('Top 5 inventory recommendations:')
    print(inventory_df.head().to_string(index=False))


if __name__ == '__main__':
    main()
