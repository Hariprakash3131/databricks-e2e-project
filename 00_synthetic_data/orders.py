"""Builds orders. Used for the historical CSV now and the live Event Hub stream later."""
import json
import random
from datetime import datetime, timedelta

import pandas as pd

import config


def pick_items(rng: random.Random, menu_for_restaurant: list[dict]) -> list[dict]:
    """1 to 5 different dishes, quantity 1 to 3 each (about 3 lines per order on average)."""
    chosen = rng.sample(menu_for_restaurant, rng.randint(1, 5))
    lines = []
    for item in chosen:
        qty = rng.randint(1, 3)
        unit_price = float(item["price"])
        lines.append({
            "item_id": item["item_id"],
            "name": item["name"],
            "category": item["category"],
            "quantity": qty,
            "unit_price": unit_price,
            "subtotal": round(qty * unit_price, 2),
        })
    return lines


def build_order(rng: random.Random, order_id: str, order_ts: datetime,
                customer_ids: list[str], menu_by_restaurant: dict[str, list[dict]]) -> dict:
    """One order in the shared schema (same fields for batch and streaming)."""
    restaurant_id = rng.choice(list(menu_by_restaurant))
    items = pick_items(rng, menu_by_restaurant[restaurant_id])
    return {
        "order_id": order_id,
        "timestamp": order_ts.strftime("%Y-%m-%d %H:%M:%S"),
        "restaurant_id": restaurant_id,
        "customer_id": rng.choice(customer_ids),
        "order_type": rng.choices(config.ORDER_TYPES, config.ORDER_TYPE_WEIGHTS)[0],
        "items": json.dumps(items),
        "total_amount": round(sum(line["subtotal"] for line in items), 2),
        "payment_method": rng.choices(config.PAYMENT_METHODS, config.PAYMENT_WEIGHTS)[0],
        "order_status": rng.choices(config.ORDER_STATUSES, config.ORDER_STATUS_WEIGHTS)[0],
    }


def random_order_time(rng: random.Random) -> datetime:
    """A random moment in the last HISTORY_DAYS, weighted toward lunch and dinner."""
    day = config.HISTORY_END_DATE - timedelta(days=rng.randint(1, config.HISTORY_DAYS))
    hours, weights = zip(*config.HOUR_WEIGHTS.items())
    hour = rng.choices(hours, weights)[0]
    return datetime(day.year, day.month, day.day, hour, rng.randint(0, 59), rng.randint(0, 59))


def make_historical_orders(rng: random.Random, customers: pd.DataFrame,
                           menu_items: pd.DataFrame) -> pd.DataFrame:
    customer_ids = customers["customer_id"].tolist()
    menu_by_restaurant = {
        rid: group.to_dict("records") for rid, group in menu_items.groupby("restaurant_id")
    }
    times = sorted(random_order_time(rng) for _ in range(config.NUM_HISTORICAL_ORDERS))
    rows = [
        build_order(rng, f"ORD-{i + 1:06d}", ts, customer_ids, menu_by_restaurant)
        for i, ts in enumerate(times)
    ]
    return pd.DataFrame(rows)