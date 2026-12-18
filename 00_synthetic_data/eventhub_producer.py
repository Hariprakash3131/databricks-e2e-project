"""Live order producer: sends one fake order to Azure Event Hubs every few seconds.

Run from the project root (with .venv active):
    python 00_synthetic_data/eventhub_producer.py --dry-run --max-orders 3   # print only, no Azure
    python 00_synthetic_data/eventhub_producer.py --max-orders 10            # send 10 orders
    python 00_synthetic_data/eventhub_producer.py                             # run until Ctrl+C
"""
import argparse
import json
import os
import random
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
from dotenv import load_dotenv

from orders import build_order

HERE = Path(__file__).parent
DATA_DIR = HERE / "data"
UAE_TIME = ZoneInfo("Asia/Dubai")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Stream fake restaurant orders to Event Hubs")
    parser.add_argument("--max-orders", type=int, default=0, help="stop after N orders (0 = run forever)")
    parser.add_argument("--interval", type=float, default=3.0, help="seconds between orders")
    parser.add_argument("--dry-run", action="store_true", help="print orders instead of sending them")
    return parser.parse_args()


def load_reference_data() -> tuple[list[str], dict[str, list[dict]]]:
    """Reuse the same customers and menu as the CSVs, so streamed orders join cleanly later."""
    customers = pd.read_csv(DATA_DIR / "customers.csv")
    menu_items = pd.read_csv(DATA_DIR / "menu_items.csv")
    menu_by_restaurant = {
        rid: group.to_dict("records") for rid, group in menu_items.groupby("restaurant_id")
    }
    return customers["customer_id"].tolist(), menu_by_restaurant


def make_sender(dry_run: bool):
    """Returns (send_function, close_function)."""
    if dry_run:
        return (lambda payload: None), (lambda: None)

    from azure.eventhub import EventData, EventHubProducerClient

    load_dotenv(HERE.parent / ".env")
    conn_str = os.getenv("EVENTHUB_CONNECTION_STRING")
    hub_name = os.getenv("EVENTHUB_NAME", "orders")
    if not conn_str:
        raise SystemExit("EVENTHUB_CONNECTION_STRING is missing. Add it to the .env file in the project root.")

    producer = EventHubProducerClient.from_connection_string(conn_str, eventhub_name=hub_name)

    def send(payload: str) -> None:
        batch = producer.create_batch()
        batch.add(EventData(payload))
        producer.send_batch(batch)

    return send, producer.close


def main() -> None:
    args = parse_args()
    rng = random.Random()                      # no seed: every live order is new
    customer_ids, menu_by_restaurant = load_reference_data()
    send, close = make_sender(args.dry_run)

    mode = "DRY RUN (nothing sent)" if args.dry_run else "SENDING to Event Hubs"
    print(f"{mode}. One order every {args.interval}s. Press Ctrl+C to stop.\n")

    sent = 0
    try:
        while args.max_orders == 0 or sent < args.max_orders:
            now = datetime.now(UAE_TIME)
            order_id = f"ORD-S{now:%Y%m%d%H%M%S}{rng.randint(100, 999)}"
            order = build_order(rng, order_id, now.replace(tzinfo=None), customer_ids, menu_by_restaurant)
            order["order_status"] = "completed"   # live orders arrive as completed
            send(json.dumps(order))
            sent += 1
            n_items = len(json.loads(order["items"]))
            print(f"[{sent}] {order['order_id']} | {order['restaurant_id']} | "
                  f"{n_items} items | AED {order['total_amount']:.2f}")
            if args.max_orders == 0 or sent < args.max_orders:
                time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\nStopped by you (Ctrl+C).")
    finally:
        close()
        print(f"Total orders {'printed' if args.dry_run else 'sent'}: {sent}")


if __name__ == "__main__":
    main()