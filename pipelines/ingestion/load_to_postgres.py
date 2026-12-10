""" The ETL process"""

import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text, MetaData, Table
from sqlalchemy.dialects.postgresql import insert

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not set in the environment variables.")

BASE_DIR = Path(__file__).resolve().parents[2]
RAW_DIR = BASE_DIR / "data" / "raw"

engine = create_engine(DATABASE_URL)

def extract():
    print("Extracting data from CSV files...")

    customers = pd.read_csv(RAW_DIR / "customers.csv", parse_dates=["registration_date"])

    products = pd.read_csv(RAW_DIR / "products.csv")

    transactions = pd.read_csv(RAW_DIR / "transactions.csv", parse_dates=["transaction_timestamp"])

    return customers, products, transactions

def transform(customers, products, transactions):
    print("Validating and transforming data...")

    datasets = {
        "customers": customers,
        "products": products,
        "transactions": transactions
    }

    required_columns = {
        "customers": ["customer_id", "name", "email", "country", "registration_date"],
        "products": ["product_id", "name", "category", "price"],
        "transactions": ["transaction_id", "customer_id", "product_id", "amount", "payment_method", "country", "transaction_timestamp", "is_fraud"]
    }

    for name, df in datasets.items():
        missing_columns = set(required_columns[name]) - set(df.columns) # expect columns - actual columns

        if missing_columns:
            raise ValueError(f"Missing columns in {name} dataset: {missing_columns}")

        if df.isnull().any().any():
            raise ValueError(f"Null values found in {name} dataset.")

    # check primary key uniqueness
    for name, df in datasets.items():
        primary_column = df.iloc[:, 0]
        if primary_column.duplicated().any():
            raise ValueError(f"Duplicate values found in primary key column of {name} dataset.")

    # check transactions foreign key constraints
    valid_customers = set(customers["customer_id"])
    valid_products = set(products["product_id"])

    if not transactions["customer_id"].isin(valid_customers).all():
        raise ValueError("Transactions contain unknown customers")

    if not transactions["product_id"].isin(valid_products).all():
        raise ValueError("Transactions contain unknown products")

    if not transactions["is_fraud"].isin([0, 1]).all():
        raise ValueError("Invalid fraud labels")

    if (transactions["amount"] < 0).any():
        raise ValueError("Negative transaction amounts found")

    # Ensure timestamps are in UTC (timezone-aware)
    transactions["transaction_timestamp"] = (
        pd.to_datetime(
            transactions["transaction_timestamp"],
            utc=True,
        )
    )

    return customers, products, transactions

def load(customers, products, transactions):
    print("Loading data incrementally...")

    metadata = MetaData()

    customers_table = Table(
        "customers",
        metadata,
        autoload_with=engine,
    )

    products_table = Table(
        "products",
        metadata,
        autoload_with=engine
    )

    transactions_table = Table(
        "transactions",
        metadata,
        autoload_with=engine,
    )

    with engine.begin() as connection:
       customers_inserted = load_table(
           connection,
           customers_table,
           customers,
           "customer_id"
       )

       products_inserted = load_table(
           connection,
           products_table,
           products,
           "product_id"
       )

       transactions_inserted = load_table(
           connection,
           transactions_table,
           transactions,
           "transaction_id"
       )

    print("\nIncremental loading summary:")
    print(f"Customers inserted: {customers_inserted}")
    print(f"Products inserted: {products_inserted}")
    print(f"Transactions inserted: {transactions_inserted}")

def load_table(connection, table, dataframe, primary_key):
    records = dataframe.to_dict(orient="records")

    if not records:
        return 0

    statement = insert(table).on_conflict_do_nothing(
        index_elements=[primary_key]
    )

    inserted = 0

    # process records in batches of 1.000
    for start in range(0, len(records), 1000):
        batch = records[start:start + 1000]

        result = connection.execute(statement, batch)
        inserted += result.rowcount

    return inserted


def main():
    customers, products, transactions = extract()

    customers, products, transactions = transform(
        customers, 
        products, 
        transactions
    )

    load(customers, products, transactions)

    print("\nETL summary:")
    print(f"Customers loaded: {len(customers)}")
    print(f"Products loaded: {len(products)}")
    print(f"Transactions loaded: {len(transactions)}")


if __name__ == "__main__":
    main()