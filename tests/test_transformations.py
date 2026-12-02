import pandas as pd

from src.transform.transform_data import (
    clean_customers,
    clean_products,
    clean_orders,
)


def test_customer_cleaning():
    customers = pd.DataFrame([
        ["C001", "Aarav", "aarav@example.com", "Pune", "India"],
        ["C001", "Aarav Duplicate", "duplicate@example.com", "Pune", "India"],
        ["C002", "Priya", None, "Mumbai", "India"],
    ], columns=[
        "customer_id", "customer_name", "email", "city", "country"
    ])

    result = clean_customers(customers)

    assert len(result) == 1
    assert result.iloc[0]["customer_id"] == "C001"


def test_product_cleaning():
    products = pd.DataFrame([
        ["P001", "Laptop", "Electronics", 50000],
        ["P002", "Invalid Product", "Electronics", -500],
    ], columns=["product_id", "product_name", "category", "unit_price"])

    result = clean_products(products)

    assert len(result) == 1
    assert result.iloc[0]["product_id"] == "P001"


def test_order_cleaning():
    orders = pd.DataFrame([
        ["O001", "C001", "P001", "2026-11-01", 2, 500],
        ["O002", "C001", "P001", "invalid-date", 1, 500],
        ["O003", "C999", "P001", "2026-11-03", 1, 500],
        ["O004", "C001", "P001", "2026-11-04", 0, 500],
    ], columns=[
        "order_id", "customer_id", "product_id",
        "order_date", "quantity", "unit_price"
    ])

    customers = pd.DataFrame({"customer_id": ["C001"]})
    products = pd.DataFrame({"product_id": ["P001"]})

    result = clean_orders(orders, customers, products)

    assert len(result) == 1
    assert result.iloc[0]["total_amount"] == 1000
