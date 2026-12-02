from datetime import date

from sqlalchemy import (
    CheckConstraint,
    Date,
    ForeignKey,
    Integer,
    Numeric,
    String,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class DimCustomer(Base):
    __tablename__ = "dim_customers"

    customer_key: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    customer_name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(150), unique=True)
    city: Mapped[str] = mapped_column(String(80))
    country: Mapped[str] = mapped_column(String(80))


class DimProduct(Base):
    __tablename__ = "dim_products"

    product_key: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    product_name: Mapped[str] = mapped_column(String(120))
    category: Mapped[str] = mapped_column(String(80))
    unit_price: Mapped[float] = mapped_column(Numeric(12, 2))


class FactOrder(Base):
    __tablename__ = "fact_orders"
    __table_args__ = (
        CheckConstraint("quantity > 0", name="check_positive_quantity"),
        CheckConstraint("unit_price >= 0", name="check_nonnegative_price"),
        CheckConstraint("total_amount >= 0", name="check_nonnegative_total"),
    )

    order_line_key: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[str] = mapped_column(String(40), index=True)
    customer_key: Mapped[int] = mapped_column(
        ForeignKey("dim_customers.customer_key")
    )
    product_key: Mapped[int] = mapped_column(
        ForeignKey("dim_products.product_key")
    )
    order_date: Mapped[date] = mapped_column(Date)
    quantity: Mapped[int] = mapped_column(Integer)
    unit_price: Mapped[float] = mapped_column(Numeric(12, 2))
    total_amount: Mapped[float] = mapped_column(Numeric(14, 2))
