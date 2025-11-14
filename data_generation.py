"""
Generate synthetic e-commerce datasets and persist them as CSV files.

Outputs:
    ecom_data/customers.csv
    ecom_data/products.csv
    ecom_data/orders.csv
    ecom_data/order_items.csv
    ecom_data/payments.csv
"""

from __future__ import annotations

import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List

import numpy as np
import pandas as pd
from faker import Faker

# ----------------------------
# Configuration
# ----------------------------

DATA_DIR = Path("ecom_data")

TOTAL_CUSTOMERS = 500
TOTAL_PRODUCTS = 300
TOTAL_ORDERS = 2000
TOTAL_ORDER_ITEMS = 4000
TOTAL_PAYMENTS = 2000

START_DATE = datetime(2023, 1, 1)
END_DATE = datetime(2024, 12, 31)

PRODUCT_CATEGORIES = [
    "Electronics",
    "Home & Garden",
    "Sports & Outdoors",
    "Health & Beauty",
    "Toys & Games",
    "Books",
    "Clothing",
    "Grocery",
]

PAYMENT_METHODS = ["credit_card", "paypal", "apple_pay", "google_pay", "bank_transfer"]
PAYMENT_STATUSES = ["paid", "pending", "failed", "refunded"]
COUNTRIES = [
    "United States",
    "Canada",
    "United Kingdom",
    "Germany",
    "France",
    "Australia",
    "India",
    "Brazil",
]


def daterange() -> datetime:
    delta = END_DATE - START_DATE
    return START_DATE + timedelta(days=random.randint(0, delta.days))


def currency(value: float) -> float:
    return round(value, 2)


def generate_customers(fake: Faker) -> pd.DataFrame:
    records: List[Dict[str, str]] = []
    for customer_id in range(1, TOTAL_CUSTOMERS + 1):
        name = fake.name()
        email = fake.unique.email()
        signup_date = fake.date_between_dates(date_start=START_DATE, date_end=END_DATE)
        country = random.choice(COUNTRIES)
        records.append(
            {
                "customer_id": customer_id,
                "name": name,
                "email": email,
                "signup_date": signup_date.strftime("%Y-%m-%d"),
                "country": country,
            }
        )
    return pd.DataFrame(records)


def generate_products(fake: Faker) -> pd.DataFrame:
    records = []
    for product_id in range(1, TOTAL_PRODUCTS + 1):
        product_name = fake.catch_phrase()
        category = random.choice(PRODUCT_CATEGORIES)
        base_price = np.clip(np.random.normal(75, 40), 5, 500)
        records.append(
            {
                "product_id": product_id,
                "product_name": product_name,
                "category": category,
                "price": currency(base_price),
            }
        )
    return pd.DataFrame(records)


def generate_orders() -> pd.DataFrame:
    records = []
    for order_id in range(1, TOTAL_ORDERS + 1):
        customer_id = random.randint(1, TOTAL_CUSTOMERS)
        order_date = daterange().strftime("%Y-%m-%d")
        records.append(
            {
                "order_id": order_id,
                "customer_id": customer_id,
                "order_date": order_date,
                "total_amount": 0.0,
            }
        )
    return pd.DataFrame(records)


def generate_order_items(products_df: pd.DataFrame, orders_df: pd.DataFrame) -> pd.DataFrame:
    records = []

    # Guarantee at least one item per order
    for order_id in orders_df["order_id"]:
        product = products_df.sample(1).iloc[0]
        quantity = random.randint(1, 4)
        item_price = product["price"] * random.uniform(0.9, 1.1)
        records.append(
            {
                "order_item_id": len(records) + 1,
                "order_id": int(order_id),
                "product_id": int(product["product_id"]),
                "quantity": quantity,
                "item_price": currency(item_price),
            }
        )

    # Add the remaining items to reach TOTAL_ORDER_ITEMS
    remaining = TOTAL_ORDER_ITEMS - len(records)
    order_ids = orders_df["order_id"].tolist()
    while remaining > 0:
        order_id = random.choice(order_ids)
        product = products_df.sample(1).iloc[0]
        quantity = random.randint(1, 4)
        item_price = product["price"] * random.uniform(0.9, 1.1)
        records.append(
            {
                "order_item_id": len(records) + 1,
                "order_id": int(order_id),
                "product_id": int(product["product_id"]),
                "quantity": quantity,
                "item_price": currency(item_price),
            }
        )
        remaining -= 1

    return pd.DataFrame(records)


def reconcile_order_totals(orders_df: pd.DataFrame, order_items_df: pd.DataFrame) -> pd.DataFrame:
    order_totals = (
        order_items_df.assign(line_total=lambda df: df["quantity"] * df["item_price"])
        .groupby("order_id")["line_total"]
        .sum()
        .round(2)
    )
    orders_df = orders_df.copy()
    orders_df["total_amount"] = orders_df["order_id"].map(order_totals).fillna(0).round(2)
    return orders_df


def generate_payments(orders_df: pd.DataFrame) -> pd.DataFrame:
    records = []
    payment_status_weights = [0.8, 0.1, 0.05, 0.05]
    for payment_id, order_id in enumerate(range(1, TOTAL_PAYMENTS + 1), start=1):
        # align payment with order id (assuming one payment per order)
        order = orders_df.loc[orders_df["order_id"] == order_id].iloc[0]
        order_date = datetime.strptime(order["order_date"], "%Y-%m-%d")
        payment_date = order_date + timedelta(days=random.randint(0, 7))
        payment_method = random.choice(PAYMENT_METHODS)
        payment_status = random.choices(PAYMENT_STATUSES, weights=payment_status_weights, k=1)[0]
        records.append(
            {
                "payment_id": payment_id,
                "order_id": int(order_id),
                "payment_method": payment_method,
                "payment_date": payment_date.strftime("%Y-%m-%d"),
                "payment_status": payment_status,
            }
        )
    return pd.DataFrame(records)


def save_csv(df: pd.DataFrame, filename: str) -> None:
    path = DATA_DIR / filename
    df.to_csv(path, index=False)
    print(f"[+] Created {path} with {len(df)} rows.")


def main() -> None:
    random.seed(42)
    np.random.seed(42)
    fake = Faker()
    fake.seed_instance(42)

    DATA_DIR.mkdir(exist_ok=True)

    customers_df = generate_customers(fake)
    products_df = generate_products(fake)
    orders_df = generate_orders()
    order_items_df = generate_order_items(products_df, orders_df)
    orders_df = reconcile_order_totals(orders_df, order_items_df)
    payments_df = generate_payments(orders_df)

    save_csv(customers_df, "customers.csv")
    save_csv(products_df, "products.csv")
    save_csv(orders_df, "orders.csv")
    save_csv(order_items_df, "order_items.csv")
    save_csv(payments_df, "payments.csv")

    print("Synthetic e-commerce dataset ready in ./ecom_data")


if __name__ == "__main__":
    main()

