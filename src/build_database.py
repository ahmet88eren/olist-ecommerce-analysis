"""
Step 2: Clean the raw CSV files with pandas and load them into a SQLite database.

Output: data/olist.db
"""

import sqlite3
from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
DB_PATH = PROJECT_DIR / "data" / "olist.db"


def read_csv(file_name):
    """Read one raw CSV file. 'utf-8-sig' also removes a hidden BOM character if present."""
    return pd.read_csv(RAW_DIR / file_name, encoding="utf-8-sig")


def clean_orders(orders):
    """Convert text dates to real datetime values."""
    date_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for col in date_columns:
        orders[col] = pd.to_datetime(orders[col], errors="coerce")
    return orders


def clean_products(products, translation):
    """Fix misspelled column names and add English category names."""
    products = products.rename(columns={
        "product_name_lenght": "product_name_length",
        "product_description_lenght": "product_description_length",
    })

    products = products.merge(translation, on="product_category_name", how="left")

    # A few categories have no English translation: fall back to the Portuguese name.
    products["product_category_name_english"] = (
        products["product_category_name_english"]
        .fillna(products["product_category_name"])
        .fillna("unknown")
    )
    return products


def clean_reviews(reviews):
    """Keep only one review per order (the most recent one)."""
    reviews["review_creation_date"] = pd.to_datetime(reviews["review_creation_date"])
    reviews = reviews.sort_values("review_creation_date")
    reviews = reviews.drop_duplicates(subset="order_id", keep="last")
    return reviews


def main():
    print("Reading CSV files...")
    customers = read_csv("olist_customers_dataset.csv")
    orders = clean_orders(read_csv("olist_orders_dataset.csv"))
    order_items = read_csv("olist_order_items_dataset.csv")
    payments = read_csv("olist_order_payments_dataset.csv")
    reviews = clean_reviews(read_csv("olist_order_reviews_dataset.csv"))
    sellers = read_csv("olist_sellers_dataset.csv")
    products = clean_products(
        read_csv("olist_products_dataset.csv"),
        read_csv("product_category_name_translation.csv"),
    )

    tables = {
        "customers": customers,
        "orders": orders,
        "order_items": order_items,
        "payments": payments,
        "reviews": reviews,
        "sellers": sellers,
        "products": products,
    }

    # Start from an empty database every time so the script can be re-run safely.
    if DB_PATH.exists():
        DB_PATH.unlink()

    print(f"Writing tables to {DB_PATH.name} ...")
    with sqlite3.connect(DB_PATH) as conn:
        for name, df in tables.items():
            df.to_sql(name, conn, index=False)
            print(f"  {name:<12} {len(df):>7,} rows")

        # Indexes make the JOINs in the analysis queries much faster.
        conn.executescript("""
            CREATE INDEX idx_orders_order      ON orders(order_id);
            CREATE INDEX idx_orders_customer   ON orders(customer_id);
            CREATE INDEX idx_items_order       ON order_items(order_id);
            CREATE INDEX idx_items_product     ON order_items(product_id);
            CREATE INDEX idx_payments_order    ON payments(order_id);
            CREATE INDEX idx_reviews_order     ON reviews(order_id);
            CREATE INDEX idx_customers_id      ON customers(customer_id);
            CREATE INDEX idx_products_id       ON products(product_id);
        """)

    print("Database ready.")


if __name__ == "__main__":
    main()
