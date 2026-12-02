import json
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORT_DIR = PROCESSED_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


def generate_report():
    raw_customers = pd.read_csv(RAW_DIR / "customers.csv")
    raw_products = pd.read_csv(RAW_DIR / "products.csv")
    raw_orders = pd.read_csv(RAW_DIR / "orders.csv")

    clean_customers = pd.read_csv(PROCESSED_DIR / "customers_clean.csv")
    clean_products = pd.read_csv(PROCESSED_DIR / "products_clean.csv")
    clean_orders = pd.read_csv(PROCESSED_DIR / "orders_clean.csv")

    report = {
        "pipeline": "DataFlow360",
        "quality_summary": {
            "customers": {
                "raw_records": len(raw_customers),
                "accepted_records": len(clean_customers),
                "rejected_records": len(raw_customers) - len(clean_customers),
                "duplicate_customer_ids": int(
                    raw_customers["customer_id"].duplicated().sum()
                ),
                "missing_customer_emails": int(
                    raw_customers["email"].isna().sum()
                ),
            },
            "products": {
                "raw_records": len(raw_products),
                "accepted_records": len(clean_products),
                "rejected_records": len(raw_products) - len(clean_products),
                "invalid_product_prices": int(
                    (pd.to_numeric(raw_products["unit_price"], errors="coerce") < 0).sum()
                ),
            },
            "orders": {
                "raw_records": len(raw_orders),
                "accepted_records": len(clean_orders),
                "rejected_records": len(raw_orders) - len(clean_orders),
                "duplicate_order_ids": int(
                    raw_orders["order_id"].duplicated().sum()
                ),
                "invalid_quantities": int(
                    (pd.to_numeric(raw_orders["quantity"], errors="coerce") <= 0).sum()
                ),
                "invalid_dates": int(
                    pd.to_datetime(raw_orders["order_date"], errors="coerce").isna().sum()
                ),
            },
        },
    }

    report_path = REPORT_DIR / "data_quality_report.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("Data quality report generated successfully!")
    print(json.dumps(report, indent=4))
    print(f"\nSaved to: {report_path}")


if __name__ == "__main__":
    generate_report()
