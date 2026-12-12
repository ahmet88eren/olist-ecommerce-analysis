"""Download the raw Olist CSV files into data/raw/."""

import sys
from pathlib import Path
from urllib.request import urlretrieve

BASE_URL = "https://raw.githubusercontent.com/olist/work-at-olist-data/master/datasets/"

FILES = [
    "olist_customers_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "product_category_name_translation.csv",
]

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    for file_name in FILES:
        target = RAW_DIR / file_name
        if target.exists():
            print(f"Already downloaded: {file_name}")
            continue

        print(f"Downloading {file_name} ...")
        temp = target.with_suffix(".part")
        try:
            urlretrieve(BASE_URL + file_name, temp)
        except Exception as error:
            temp.unlink(missing_ok=True)
            print(f"\nDownload failed: {error}")
            print("Download the files manually from")
            print("https://github.com/olist/work-at-olist-data/tree/master/datasets")
            print(f"and put them into {RAW_DIR}")
            sys.exit(1)
        temp.rename(target)

    print("Done:", RAW_DIR)


if __name__ == "__main__":
    main()
