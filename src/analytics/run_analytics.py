from sqlalchemy import text

from src.database.connection import engine


QUERIES = {
    "Revenue by Product Category": """
        SELECT
            p.category,
            SUM(f.total_amount) AS total_revenue,
            SUM(f.quantity) AS units_sold
        FROM fact_orders f
        JOIN dim_products p
            ON f.product_key = p.product_key
        GROUP BY p.category
        ORDER BY total_revenue DESC;
    """,

    "Top 5 Customers by Spending": """
        SELECT
            c.customer_name,
            c.city,
            COUNT(DISTINCT f.order_id) AS total_orders,
            SUM(f.total_amount) AS total_spending
        FROM fact_orders f
        JOIN dim_customers c
            ON f.customer_key = c.customer_key
        GROUP BY c.customer_key, c.customer_name, c.city
        ORDER BY total_spending DESC
        LIMIT 5;
    """,

    "Daily Sales Performance": """
        SELECT
            order_date,
            COUNT(DISTINCT order_id) AS total_orders,
            SUM(quantity) AS units_sold,
            SUM(total_amount) AS daily_revenue
        FROM fact_orders
        GROUP BY order_date
        ORDER BY order_date;
    """,
}


def run_analytics():
    with engine.connect() as connection:
        for report_name, query in QUERIES.items():
            print("\n" + "=" * 65)
            print(report_name.upper())
            print("=" * 65)

            result = connection.execute(text(query))
            rows = result.fetchall()
            columns = list(result.keys())

            if not rows:
                print("No records found.")
                continue

            print(" | ".join(columns))
            print("-" * 65)

            for row in rows:
                print(" | ".join(str(value) for value in row))


if __name__ == "__main__":
    run_analytics()
