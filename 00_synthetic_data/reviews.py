"""Builds customer reviews from templates, for a small share of completed orders."""
import json
import random
from datetime import datetime, timedelta

import pandas as pd

import config

POSITIVE = [
    "Loved the {dish}. Full of flavour and arrived hot. Will order again!",
    "The {dish} was outstanding and the staff were very friendly.",
    "Great value for money. Generous portions and the {dish} was perfect.",
    "Quick delivery and the {dish} tasted just like home.",
    "Best {dish} in the city, hands down.",
]
NEUTRAL = [
    "The {dish} was okay, nothing special. Service was average.",
    "Decent food but a bit pricey for the portion size of the {dish}.",
    "Delivery took a while but the {dish} was fine.",
    "Good {dish}, though it could have been a little spicier.",
]
NEGATIVE = [
    "The {dish} arrived cold and the delivery was over an hour late.",
    "Very small portion of {dish} for the price. Not worth it.",
    "The {dish} was too oily and tasted stale. Disappointed.",
    "Order was wrong and the {dish} was missing. Delivery guy was rude.",
    "Overpriced. The {dish} was bland and the portion was tiny.",
]

# rating -> which template set to use
RATING_WEIGHTS = {5: 30, 4: 25, 3: 15, 2: 15, 1: 15}


def make_reviews(rng: random.Random, orders: pd.DataFrame) -> pd.DataFrame:
    completed = orders[orders["order_status"] == "completed"]
    sample = completed.sample(n=config.NUM_REVIEWS, random_state=config.SEED).sort_values("timestamp")
    ratings, weights = zip(*RATING_WEIGHTS.items())

    rows = []
    for i, order in enumerate(sample.itertuples(index=False)):
        rating = rng.choices(ratings, weights)[0]
        templates = POSITIVE if rating >= 4 else NEUTRAL if rating == 3 else NEGATIVE
        dish = rng.choice([line["name"] for line in json.loads(order.items)])
        order_ts = datetime.strptime(order.timestamp, "%Y-%m-%d %H:%M:%S")
        review_ts = order_ts + timedelta(hours=rng.randint(1, 48), minutes=rng.randint(0, 59))
        review_ts = min(review_ts, datetime.now())   # never in the future
        rows.append({
            "review_id": f"REV-{i + 1:05d}",
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "restaurant_id": order.restaurant_id,
            "review_text": rng.choice(templates).format(dish=dish),
            "rating": rating,
            "review_timestamp": review_ts.strftime("%Y-%m-%d %H:%M:%S"),
        })
    return pd.DataFrame(rows)