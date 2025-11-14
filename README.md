# Synthetic E-commerce Pipeline

End-to-end workflow for generating synthetic e-commerce data, loading it into SQLite, and running an analytic join.

## Project Layout

- `data_generation.py` — builds 5 interrelated CSV files under `ecom_data/`
- `ingest_sqlite.py` — creates `ecommerce.db` and ingests the CSVs into tables
- `queries.sql` — reusable SQL join powering the report
- `run_report.py` — executes the SQL join and prints the resulting table

## Prerequisites

- Python 3.9+
- `pip install -r requirements.txt`

## Usage

1. **Generate synthetic CSVs**
   ```
   python data_generation.py
   ```
   The script prints confirmation for each of the five files created in `ecom_data/`.

2. **Load data into SQLite**
   ```
   python ingest_sqlite.py
   ```
   This builds/refreshes `ecommerce.db`, loads all CSVs, and prints row counts per table.

3. **Run the analytic join**
   ```
   python run_report.py
   ```
   Uses `queries.sql` to join `customers`, `orders`, `order_items`, and `products`, printing a tabular view sorted by `order_date DESC`.

## GitHub Preparation

Use these commands to publish the project (replace `<YOUR_REPO_URL>` with the actual remote):

```
"# Ecom-Data" 
