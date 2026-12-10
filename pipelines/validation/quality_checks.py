from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
RAW_DIR = BASE_DIR / "data" / "raw"

# Validation determines wheter it meets our requirements
def validate_transactions(df):
    errors = []

    required_columns = [
        "transaction_id",
        "customer_id",
        "product_id",
        "amount",
        "payment_method",
        "country",
        "transaction_timestamp",
        "is_fraud",
    ]

    # Required columns
    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        errors.append(f"Missing columns: {missing_columns}")
        return errors

    # Unique transaction IDs
    if df["transaction_id"].duplicated().any():
        errors.append("Duplicate transaction IDs found.")

    # Required values
    if df[required_columns].isnull().any().any():
        errors.append("Null values found in required columns.")

    # Valid amounts
    if (df["amount"] <= 0).any():
        errors.append("Negative transaction amounts found.")

    # Valid fraud labels
    if not df["is_fraud"].isin([0, 1]).all():
        errors.append("Invalid fraud labels found.")

    # Valid timestamps
    timestamp = pd.to_datetime(
        df["transaction_timestamp"],
        errors="coerce", # NaT for invalid timestamps
        utc=True,
    )

    if timestamp.isnull().any(): # null, NaN, NaT
        errors.append("Invalid timestamps found.")

    return errors

def main():
    transactions = pd.read_csv(RAW_DIR / "transactions.csv")

    errors = validate_transactions(transactions)

    if errors:
        print("DATA QUALITY FAILED")

        for error in errors:
            print(f"- {error}")

        raise SystemExit(1)

    print("DATA QUALITY PASSED")
    print(f"Validated records: {len(transactions)}")

if __name__ == "__main__":
    main()
