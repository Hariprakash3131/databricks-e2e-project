"""Generates all five CSVs into 00_synthetic_data/data.

Run from the project root:
    python 00_synthetic_data/run_generate.py
"""
import random
from pathlib import Path

from faker import Faker

import config
from orders import make_historical_orders
from reference_data import make_customers, make_menu_items, make_restaurants
from reviews import make_reviews


def main() -> None:
    rng = random.Random(config.SEED)
    fake = Faker("en_IN")
    Faker.seed(config.SEED)

    out_dir = Path(__file__).parent / config.DATA_DIR
    out_dir.mkdir(exist_ok=True)

    restaurants = make_restaurants(rng)
    menu_items = make_menu_items(rng)
    customers = make_customers(rng, fake)
    orders = make_historical_orders(rng, customers, menu_items)
    reviews = make_reviews(rng, orders)

    tables = {
        "restaurants.csv": restaurants,
        "menu_items.csv": menu_items,
        "customers.csv": customers,
        "historical_orders.csv": orders,
        "customer_reviews.csv": reviews,
    }
    for file_name, df in tables.items():
        df.to_csv(out_dir / file_name, index=False, encoding="utf-8")
        print(f"{file_name:<24} {len(df):>6,} rows")

    print(f"\nOrders from {orders['timestamp'].min()} to {orders['timestamp'].max()}")
    print(f"Saved to {out_dir.resolve()}")


if __name__ == "__main__":
    main()