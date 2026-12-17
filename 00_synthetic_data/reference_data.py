"""Builds the three reference tables: restaurants, menu items, customers."""
import random
from datetime import date, timedelta

import pandas as pd
from faker import Faker

import config


def uae_phone(rng: random.Random) -> str:
    """A UAE mobile number like +971 50 123 4567."""
    prefix = rng.choice(["50", "52", "54", "55", "56", "58"])
    return f"+971 {prefix} {rng.randint(100, 999)} {rng.randint(1000, 9999)}"


def make_restaurants(rng: random.Random) -> pd.DataFrame:
    rows = []
    for rid, name, city, address, opened in config.RESTAURANTS:
        rows.append({
            "restaurant_id": rid,
            "name": name,
            "city": city,
            "country": "UAE",
            "address": address,
            "opening_date": opened,
            "phone": uae_phone(rng),
        })
    return pd.DataFrame(rows)


def make_menu_items(rng: random.Random) -> pd.DataFrame:
    """Each outlet sells 29 of the 40 master dishes, with its own small price tweak."""
    rows = []
    for rid, *_ in config.RESTAURANTS:
        dishes = rng.sample(config.MASTER_MENU, config.MENU_ITEMS_PER_RESTAURANT)
        dishes.sort(key=lambda d: d[0])
        for item_id, name, category, base_price, ingredients, is_veg, spice in dishes:
            price = round(base_price * rng.uniform(0.95, 1.10), 2)
            rows.append({
                "restaurant_id": rid,
                "item_id": item_id,
                "name": name,
                "category": category,
                "price": price,
                "ingredients": ingredients,
                "is_vegetarian": is_veg,
                "spice_level": spice,
            })
    return pd.DataFrame(rows)


def make_customers(rng: random.Random, fake: Faker) -> pd.DataFrame:
    rows = []
    earliest = config.HISTORY_END_DATE - timedelta(days=3 * 365)
    for i in range(config.NUM_CUSTOMERS):
        first, last = fake.first_name(), fake.last_name()
        join = earliest + timedelta(days=rng.randint(0, 3 * 365 - 30))
        rows.append({
            "customer_id": f"CUST-{10000 + i}",
            "name": f"{first} {last}",
            "email": f"{first}.{last}{rng.randint(1, 99)}@example.com".lower(),
            "phone": uae_phone(rng),
            "city": rng.choice(config.CITIES),
            "join_date": join.isoformat(),
        })
    return pd.DataFrame(rows)