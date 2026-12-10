from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
RAW_DIR = BASE_DIR / "data" / "raw"

def profile_dataset(name, df):
    print(f"\n{'=' * 50}")
    print(f"DATASET: {name}")
    print(f"{'=' * 50}")

    print(f"Rows: {len(df)}")
    print(f"Columns: {len(df.columns)}")

    print("\nColumn types:")
    print(df.dtypes)

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate rows:")
    print(df.duplicated().sum())

    print("\nUnique values:")
    print(df.nunique())

def fraud_distribution(is_fraud_series):
    print("\nFraud distribution:")
    print(
        is_fraud_series
        .value_counts(normalize=True)
        .mul(100)
        .round(2)
    )

def amount_stats(amount_series):
    print("\nTransaction amount statistics:")
    print(amount_series.describe())

def main():
    customers = pd.read_csv(RAW_DIR / "customers.csv")
    products = pd.read_csv(RAW_DIR / "products.csv")
    transactions = pd.read_csv(RAW_DIR / "transactions.csv")

    profile_dataset("CUSTOMERS", customers)
    profile_dataset("PRODUCTS", products)
    profile_dataset("TRANSACTIONS", transactions)

    fraud_distribution(transactions["is_fraud"])
    amount_stats(transactions["amount"])

if __name__ == "__main__":
    main()