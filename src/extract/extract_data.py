from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"


def extract_csv(filename: str) -> pd.DataFrame:
    """Read a CSV source file into a Pandas DataFrame."""
    file_path = RAW_DATA_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(f"Source file not found: {file_path}")

    dataframe = pd.read_csv(file_path, encoding="utf-8-sig")

    print(f"Extracted {len(dataframe)} rows from {filename}")

    return dataframe


def extract_all():
    """Extract all source datasets."""
    customers = extract_csv("customers.csv")
    products = extract_csv("products.csv")
    orders = extract_csv("orders.csv")

    return customers, products, orders


if __name__ == "__main__":
    customers, products, orders = extract_all()

    print("\nExtraction summary:")
    print(f"Customers: {len(customers)}")
    print(f"Products:  {len(products)}")
    print(f"Orders:    {len(orders)}")
