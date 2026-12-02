from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def clean_customers(customers):
    customers = customers.copy()

    customers = customers.dropna(
        subset=["customer_id", "customer_name", "email", "city", "country"]
    )

    customers = customers.drop_duplicates(
        subset=["customer_id"], keep="first"
    )

    return customers.reset_index(drop=True)


def clean_products(products):
    products = products.copy()

    products["unit_price"] = pd.to_numeric(
        products["unit_price"], errors="coerce"
    )

    products = products.dropna(
        subset=["product_id", "product_name", "category", "unit_price"]
    )

    products = products[products["unit_price"] >= 0]

    products = products.drop_duplicates(
        subset=["product_id"], keep="first"
    )

    return products.reset_index(drop=True)


def clean_orders(orders, customers, products):
    orders = orders.copy()

    orders["quantity"] = pd.to_numeric(
        orders["quantity"], errors="coerce"
    )

    orders["unit_price"] = pd.to_numeric(
        orders["unit_price"], errors="coerce"
    )

    orders["order_date"] = pd.to_datetime(
        orders["order_date"], errors="coerce"
    )

    orders = orders.dropna(
        subset=[
            "order_id",
            "customer_id",
            "product_id",
            "order_date",
            "quantity",
            "unit_price",
        ]
    )

    orders = orders[
        (orders["quantity"] > 0)
        & (orders["unit_price"] >= 0)
    ]

    orders = orders.drop_duplicates(
        subset=["order_id"], keep="first"
    )

    valid_customers = set(customers["customer_id"])
    valid_products = set(products["product_id"])

    orders = orders[
        orders["customer_id"].isin(valid_customers)
        & orders["product_id"].isin(valid_products)
    ]

    orders["order_date"] = orders["order_date"].dt.date
    orders["total_amount"] = (
        orders["quantity"] * orders["unit_price"]
    ).round(2)

    return orders.reset_index(drop=True)


def save_processed_data(customers, products, orders):
    customers.to_csv(PROCESSED_DIR / "customers_clean.csv", index=False)
    products.to_csv(PROCESSED_DIR / "products_clean.csv", index=False)
    orders.to_csv(PROCESSED_DIR / "orders_clean.csv", index=False)

    print("\nProcessed datasets saved successfully.")


def transform_all(customers, products, orders):
    clean_customer_data = clean_customers(customers)
    clean_product_data = clean_products(products)

    clean_order_data = clean_orders(
        orders,
        clean_customer_data,
        clean_product_data,
    )

    print("\nTransformation summary:")
    print(f"Customers: {len(customers)} -> {len(clean_customer_data)}")
    print(f"Products:  {len(products)} -> {len(clean_product_data)}")
    print(f"Orders:    {len(orders)} -> {len(clean_order_data)}")

    save_processed_data(
        clean_customer_data,
        clean_product_data,
        clean_order_data,
    )

    return clean_customer_data, clean_product_data, clean_order_data


if __name__ == "__main__":
    from src.extract.extract_data import extract_all

    raw_customers, raw_products, raw_orders = extract_all()

    transform_all(raw_customers, raw_products, raw_orders)
