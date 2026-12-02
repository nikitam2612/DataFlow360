# DataFlow360

End-to-end Python ETL pipeline using Python, Pandas, PostgreSQL, SQLAlchemy, Docker and Pytest.

## Features
- CSV data extraction
- Data cleaning and validation
- PostgreSQL warehouse loading
- JSON data quality reports
- SQL analytics
- Automated transformation tests

## Run the pipeline

1. Install dependencies: pip install -r requirements.txt
2. Start PostgreSQL: docker compose up -d db
3. Create tables: python -m scripts.create_tables
4. Run pipeline: python -m scripts.run_pipeline
5. Run tests: python -m pytest -v

## Verified Results
- Customers: 8 accepted
- Products: 5 accepted
- Orders: 10 accepted
- Total sample revenue: INR 361,500
- Automated tests: 3 passed

## Author
Nikita Manjul

GitHub: https://github.com/nikitam2612
LinkedIn: https://linkedin.com/in/nikita-manjul-b44692297
