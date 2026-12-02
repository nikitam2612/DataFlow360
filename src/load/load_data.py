import pandas as pd

from sqlalchemy import delete
from sqlalchemy.orm import Session

from src.database.connection import engine
from src.database.models import DimCustomer, DimProduct, FactOrder


from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


def load_data():
    customers = pd.read_csv(PROCESSED_DIR / "customers_clean.csv")
    products = pd.read_csv(PROCESSED_DIR / "products_clean.csv")
    orders = pd.read_csv(PROCESSED_DIR / "orders_clean.csv")

    with Session(engine) as session:
        try:
            # Clear existing data in foreign-key-safe order.
            session.execute(delete(FactOrder))
            session.execute(delete(DimProduct))
            session.execute(delete(DimCustomer))

            customer_records = [
                DimCustomer(
                    customer_id=row["customer_id"],
                    customer_name=row["customer_name"],
                    email=row["email"],
                    city=row["city"],
                    country=row["country"],
                )
                for _, row in customers.iterrows()
            ]

            product_records = [
                DimProduct(
                    product_id=row["product_id"],
                    product_name=row["product_name"],
                    category=row["category"],
                    unit_price=row["unit_price"],
                )
                for _, row in products.iterrows()
            ]

            session.add_all(customer_records)
            session.add_all(product_records)
            session.flush()

            customer_keys = {
                customer.customer_id: customer.customer_key
                for customer in session.query(DimCustomer).all()
            }

            product_keys = {
                product.product_id: product.product_key
                for product in session.query(DimProduct).all()
            }

            order_records = [
                FactOrder(
                    order_id=row["order_id"],
                    customer_key=customer_keys[row["customer_id"]],
                    product_key=product_keys[row["product_id"]],
                    order_date=pd.to_datetime(row["order_date"]).date(),
                    quantity=int(row["quantity"]),
                    unit_price=row["unit_price"],
                    total_amount=row["total_amount"],
                )
                for _, row in orders.iterrows()
            ]

            session.add_all(order_records)
            session.commit()

            print("\nData loaded into PostgreSQL successfully!")
            print(f"Customers loaded: {len(customer_records)}")
            print(f"Products loaded:  {len(product_records)}")
            print(f"Orders loaded:    {len(order_records)}")

        except Exception:
            session.rollback()
            raise


if __name__ == "__main__":
    load_data()
