from src.extract.extract_data import extract_all
from src.transform.transform_data import transform_all
from src.load.load_data import load_data
from src.quality.data_quality_report import generate_report
from src.analytics.run_analytics import run_analytics


def main():
    print("\n" + "=" * 60)
    print("       DATAFLOW360 - END-TO-END DATA PIPELINE")
    print("=" * 60)

    print("\n[1/5] EXTRACTING RAW DATA")
    customers, products, orders = extract_all()

    print("\n[2/5] TRANSFORMING AND CLEANING DATA")
    transform_all(customers, products, orders)

    print("\n[3/5] LOADING DATA INTO POSTGRESQL")
    load_data()

    print("\n[4/5] GENERATING DATA QUALITY REPORT")
    generate_report()

    print("\n[5/5] RUNNING ANALYTICS QUERIES")
    run_analytics()

    print("\n" + "=" * 60)
    print("       DATAFLOW360 PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 60)


if __name__ == "__main__":
    main()
