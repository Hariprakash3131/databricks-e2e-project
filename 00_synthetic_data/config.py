"""Shared settings for the synthetic data generator.

Change SEED to get a different (but still repeatable) dataset.
"""
from datetime import date

SEED = 42

# How much data to make
NUM_CUSTOMERS = 500
NUM_HISTORICAL_ORDERS = 8000
NUM_REVIEWS = 78
HISTORY_DAYS = 182          # about 6 months
# Fixed so re-running gives the same CSVs. Change it to date.today() for fresh dates.
HISTORY_END_DATE = date(2026, 12, 17)

# Order options
ORDER_TYPES = ["dine_in", "takeaway", "delivery"]
ORDER_TYPE_WEIGHTS = [0.40, 0.25, 0.35]
PAYMENT_METHODS = ["cash", "card", "wallet"]
PAYMENT_WEIGHTS = [0.20, 0.55, 0.25]
ORDER_STATUSES = ["completed", "cancelled"]
ORDER_STATUS_WEIGHTS = [0.95, 0.05]

# Busy hours get more orders (hour of day -> relative weight)
HOUR_WEIGHTS = {
    11: 3, 12: 8, 13: 9, 14: 6, 15: 3, 16: 2, 17: 3,
    18: 5, 19: 8, 20: 10, 21: 9, 22: 6, 23: 2,
}

CITIES = ["Abu Dhabi", "Dubai", "Sharjah"]

# 5 outlets: 2 Abu Dhabi, 2 Dubai, 1 Sharjah
RESTAURANTS = [
    ("REST-001", "Spice Route Corniche",   "Abu Dhabi", "Corniche Road West, Abu Dhabi",  "2019-03-15"),
    ("REST-002", "Spice Route Khalifa",    "Abu Dhabi", "Khalifa City A, Abu Dhabi",      "2021-07-01"),
    ("REST-003", "Spice Route Marina",     "Dubai",     "Dubai Marina Walk, Dubai",       "2018-11-20"),
    ("REST-004", "Spice Route Karama",     "Dubai",     "Al Karama, Dubai",               "2020-02-10"),
    ("REST-005", "Spice Route Al Majaz",   "Sharjah",   "Al Majaz Waterfront, Sharjah",   "2022-09-05"),
]

MENU_ITEMS_PER_RESTAURANT = 29     # 5 x 29 = 145 menu rows

# Master menu: (item_id, name, category, base_price_aed, ingredients, is_vegetarian, spice_level 0-3)
MASTER_MENU = [
    ("ITEM-001", "Samosa (2 pcs)",          "Starters",    14, "potato, peas, pastry, spices",          1, 1),
    ("ITEM-002", "Onion Bhaji",             "Starters",    16, "onion, gram flour, chilli",              1, 1),
    ("ITEM-003", "Paneer Tikka",            "Starters",    32, "paneer, yoghurt, peppers, spices",       1, 2),
    ("ITEM-004", "Chicken 65",              "Starters",    34, "chicken, curry leaves, chilli",          0, 3),
    ("ITEM-005", "Tandoori Chicken (half)", "Tandoor",     42, "chicken, yoghurt, tandoori masala",      0, 2),
    ("ITEM-006", "Chicken Tikka",           "Tandoor",     38, "chicken, yoghurt, spices",               0, 2),
    ("ITEM-007", "Seekh Kebab",             "Tandoor",     40, "minced lamb, onion, spices",             0, 2),
    ("ITEM-008", "Fish Tikka",              "Tandoor",     46, "hammour, yoghurt, ajwain",               0, 2),
    ("ITEM-009", "Butter Chicken",          "Mains",       45, "chicken, tomato, butter, cream",         0, 1),
    ("ITEM-010", "Chicken Chettinad",       "Mains",       44, "chicken, pepper, coconut, spices",       0, 3),
    ("ITEM-011", "Lamb Rogan Josh",         "Mains",       52, "lamb, kashmiri chilli, yoghurt",         0, 2),
    ("ITEM-012", "Mutton Pepper Fry",       "Mains",       54, "mutton, black pepper, curry leaves",     0, 3),
    ("ITEM-013", "Prawn Masala",            "Mains",       58, "prawns, onion, tomato, spices",          0, 2),
    ("ITEM-014", "Kerala Fish Curry",       "Mains",       50, "fish, coconut, kokum",                   0, 2),
    ("ITEM-015", "Palak Paneer",            "Mains",       36, "spinach, paneer, garlic",                1, 1),
    ("ITEM-016", "Dal Makhani",             "Mains",       30, "black lentils, butter, cream",           1, 0),
    ("ITEM-017", "Chana Masala",            "Mains",       28, "chickpeas, onion, tomato",               1, 1),
    ("ITEM-018", "Vegetable Kurma",         "Mains",       30, "mixed vegetables, coconut, cashew",      1, 1),
    ("ITEM-019", "Chicken Biryani",         "Biryani",     42, "basmati rice, chicken, saffron",         0, 2),
    ("ITEM-020", "Mutton Biryani",          "Biryani",     52, "basmati rice, mutton, saffron",          0, 2),
    ("ITEM-021", "Vegetable Biryani",       "Biryani",     34, "basmati rice, vegetables, saffron",      1, 1),
    ("ITEM-022", "Prawn Biryani",           "Biryani",     56, "basmati rice, prawns, spices",           0, 2),
    ("ITEM-023", "Masala Dosa",             "South Indian",22, "rice batter, potato masala",             1, 1),
    ("ITEM-024", "Idli Sambar (3 pcs)",     "South Indian",18, "rice cakes, lentil sambar",              1, 1),
    ("ITEM-025", "Medu Vada (2 pcs)",       "South Indian",16, "urad dal, curry leaves",                 1, 1),
    ("ITEM-026", "Butter Naan",             "Breads",       8, "flour, butter",                          1, 0),
    ("ITEM-027", "Garlic Naan",             "Breads",      10, "flour, garlic, butter",                  1, 0),
    ("ITEM-028", "Tandoori Roti",           "Breads",       6, "whole wheat flour",                      1, 0),
    ("ITEM-029", "Malabar Parotta",         "Breads",       8, "flour, ghee",                            1, 0),
    ("ITEM-030", "Jeera Rice",              "Rice",        16, "basmati rice, cumin",                    1, 0),
    ("ITEM-031", "Steamed Rice",            "Rice",        12, "basmati rice",                           1, 0),
    ("ITEM-032", "Gulab Jamun (2 pcs)",     "Desserts",    14, "milk solids, sugar syrup",               1, 0),
    ("ITEM-033", "Rasmalai",                "Desserts",    18, "paneer, milk, saffron",                  1, 0),
    ("ITEM-034", "Kulfi",                   "Desserts",    15, "milk, pistachio, cardamom",              1, 0),
    ("ITEM-035", "Gajar Halwa",             "Desserts",    16, "carrot, milk, ghee",                     1, 0),
    ("ITEM-036", "Mango Lassi",             "Beverages",   15, "mango, yoghurt",                         1, 0),
    ("ITEM-037", "Masala Chai",             "Beverages",    8, "tea, milk, spices",                      1, 0),
    ("ITEM-038", "Fresh Lime Soda",         "Beverages",   12, "lime, soda",                             1, 0),
    ("ITEM-039", "Filter Coffee",           "Beverages",   10, "coffee, milk",                           1, 0),
    ("ITEM-040", "Salted Lassi",            "Beverages",   12, "yoghurt, salt, cumin",                   1, 0),
]

# Where the CSVs are written (relative to this folder)
DATA_DIR = "data"