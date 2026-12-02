from src.database.connection import engine
from src.database.models import Base


def main():
    Base.metadata.create_all(bind=engine)

    print("DataFlow360 warehouse tables created successfully!")

    for table_name in Base.metadata.tables:
        print(f"Created table: {table_name}")


if __name__ == "__main__":
    main()
