
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"



def create_spark_session():
    """Create a lightweight local Spark session."""
    return (
        SparkSession.builder
        .master("local[1]")
        .appName("DataFlow360-Spark-ETL")
        .config("spark.driver.memory", "512m")
        .config("spark.sql.shuffle.partitions", "2")
        .config("spark.hadoop.fs.file.impl",
                "org.apache.hadoop.fs.RawLocalFileSystem")
        .config("spark.hadoop.fs.permissions.umask-mode", "000")
        .getOrCreate()
    )



def transform_customers(spark):
    """Clean customer records."""
    customers = (
        spark.read
        .option("header", True)
        .option("inferSchema", True)
        .csv(str(RAW_DATA_DIR / "customers.csv"))
    )

    return (
        customers
        .dropna(subset=[
            "customer_id",
            "customer_name",
            "email",
            "city",
            "country",
        ])
        .dropDuplicates(["customer_id"])
    )


def transform_products(spark):
    """Clean product records."""
    products = (
        spark.read
        .option("header", True)
        .option("inferSchema", True)
        .csv(str(RAW_DATA_DIR / "products.csv"))
    )

    return (
        products
        .withColumn("unit_price", F.col("unit_price").cast("double"))
        .dropna(subset=[
            "product_id",
            "product_name",
            "category",
            "unit_price",
        ])
        .filter(F.col("unit_price") >= 0)
        .dropDuplicates(["product_id"])
    )


def transform_orders(spark, customers, products):
    """Validate and transform order records."""
    orders = (
        spark.read
        .option("header", True)
        .option("inferSchema", True)
        .csv(str(RAW_DATA_DIR / "orders.csv"))
    )

    orders = (
        orders
        # Safely parse dates: invalid dates become NULL in Spark 4.
        .withColumn(
            "order_date",
            F.expr("try_cast(order_date AS DATE)"),
        )
        .withColumn("quantity", F.col("quantity").cast("integer"))
        .withColumn("unit_price", F.col("unit_price").cast("double"))
        .dropna(subset=[
            "order_id",
            "customer_id",
            "product_id",
            "order_date",
            "quantity",
            "unit_price",
        ])
        .filter(F.col("quantity") > 0)
        .filter(F.col("unit_price") >= 0)
        .dropDuplicates(["order_id"])
    )

    # Keep only orders with valid customer and product references.
    valid_customers = customers.select("customer_id").distinct()
    valid_products = products.select("product_id").distinct()

    orders = (
        orders
        .join(valid_customers, on="customer_id", how="inner")
        .join(valid_products, on="product_id", how="inner")
        .withColumn(
            "total_amount",
            F.round(F.col("quantity") * F.col("unit_price"), 2),
        )
    )

    return orders



def save_dataframe(dataframe, filename):
    """Save a Spark DataFrame as a CSV file on Windows."""
    output_path = PROCESSED_DATA_DIR / f"{filename}.csv"

    # Convert the small final Spark DataFrame to Pandas for local CSV output.
    pandas_dataframe = dataframe.toPandas()
    pandas_dataframe.to_csv(output_path, index=False)

    print(f"Saved Spark output: {output_path}")



def run_spark_pipeline():
    """Execute the DataFlow360 Spark transformation pipeline."""
    spark = create_spark_session()
    spark.sparkContext.setLogLevel("ERROR")

    try:
        PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

        print("\nStarting DataFlow360 PySpark pipeline...")

        customers = transform_customers(spark)
        products = transform_products(spark)
        orders = transform_orders(spark, customers, products)

        print("\nTransformation results:")
        print(f"Customers accepted: {customers.count()}")
        print(f"Products accepted:  {products.count()}")
        print(f"Orders accepted:    {orders.count()}")

        print("\nTotal order revenue:")
        orders.select(
            F.round(F.sum("total_amount"), 2).alias("total_revenue")
        ).show()

        save_dataframe(customers, "spark_customers")
        save_dataframe(products, "spark_products")
        save_dataframe(orders, "spark_orders")

        print("\nDATAFLOW360 PYSPARK PIPELINE COMPLETED SUCCESSFULLY!")

    finally:
        spark.stop()


if __name__ == "__main__":
    run_spark_pipeline()

