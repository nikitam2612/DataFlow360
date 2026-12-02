
import pytest

from pyspark.sql import SparkSession

from src.spark.spark_transform import (
    transform_customers,
    transform_products,
    transform_orders,
)


@pytest.fixture(scope="module")
def spark():
    """Create one lightweight Spark session for all tests."""
    session = (
        SparkSession.builder
        .master("local[1]")
        .appName("DataFlow360-Spark-Tests")
        .config("spark.driver.memory", "512m")
        .config("spark.sql.shuffle.partitions", "2")
        .getOrCreate()
    )

    session.sparkContext.setLogLevel("ERROR")

    yield session

    session.stop()


def test_spark_customer_transformation(spark):
    customers = transform_customers(spark)

    assert customers.count() == 8
    assert customers.filter(
        customers.email.isNull()
    ).count() == 0

    assert customers.select("customer_id").distinct().count() == 8


def test_spark_product_transformation(spark):
    products = transform_products(spark)

    assert products.count() == 5
    assert products.filter(
        products.unit_price < 0
    ).count() == 0

    assert products.select("product_id").distinct().count() == 5


def test_spark_order_transformation(spark):
    customers = transform_customers(spark)
    products = transform_products(spark)

    orders = transform_orders(spark, customers, products)

    assert orders.count() == 10

    assert orders.filter(
        orders.quantity <= 0
    ).count() == 0

    assert orders.filter(
        orders.total_amount < 0
    ).count() == 0

    revenue = orders.agg({"total_amount": "sum"}).first()[0]

    assert revenue == 361500.0
