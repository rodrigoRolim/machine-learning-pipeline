import random
import uuid
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd
from faker import Faker

fake = Faker("pt_BR") # Set locale to Brazilian Portuguese
Faker.seed(42) # Seed for reproducibility
random.seed(42) # Seed for reproducibility
np.random.seed(42) # Seed for reproducibility

NUM_CUSTOMERS = 1000
NUM_PRODUCTS = 100
NUM_TRANSACTIONS = 10000

PRODUCT_CATEGORIES = [
    "electronics",
    "clothing",
    "home",
    "sports",
    "beauty",
]

PAYMENT_METHODS = [
    "credit_card",
    "debit_card",
    "pix",
    "boleto",
]

COUNTRIES = ["BR", "US", "AR", "PT"]

def generate_customers():
    customers = []

    for _ in range(NUM_CUSTOMERS):
        customers.append({
            "customer_id": str(uuid.uuid4()),
            "name": fake.name(),
            "email": fake.email(),
            "country": random.choice(COUNTRIES),
            "registration_date": fake.date_between(
                start_date="-3y",
                end_date="today"
            )
        })

    return pd.DataFrame(customers)

def generate_products():
    products = []

    for _ in range(NUM_PRODUCTS):
        products.append({
            "product_id": str(uuid.uuid4()),
            "name": fake.word().capitalize(),
            "category": random.choice(PRODUCT_CATEGORIES),
            "price": round(random.uniform(10, 2000), 2)
        })

    return pd.DataFrame(products)

def generate_transactions(customers, products):
    transactions = []

    for _ in range(NUM_TRANSACTIONS):
        customer = customers.sample(1).iloc[0] # Randomly select a customer by integer position
        product = products.sample(1).iloc[0] # Randomly select a product by integer position

        amount = round(
            float(product["price"]) * random.uniform(0.8, 1.2), # Add some variability to the price
            2,
        )

        # synthetic fraud signal for learning purposes.
        suspicious = (
            amount > 1500 and random.random() < 0.12
        )

        transactions.append({
            "transaction_id": str(uuid.uuid4()),
            "customer_id": customer["customer_id"],
            "product_id": product["product_id"],
            "amount": amount,
            "payment_method": random.choice(PAYMENT_METHODS),
            "country": customer["country"],
            "transaction_timestamp": (
                datetime.now(timezone.utc) - timedelta(days=random.randint(0, 365))
            ),
            "is_fraud": int(suspicious)
        })

    return pd.DataFrame(transactions)

def main():
    print("Generating synthetic data...")

    print("Generating customers...")
    customers = generate_customers()

    print("Generating products...")
    products = generate_products()

    print("Generating transactions...")
    transactions = generate_transactions(customers, products)

    output_dir = "data/raw"

    customers.to_csv(
        f"{output_dir}/customers.csv",
        index=False,
    )

    products.to_csv(
        f"{output_dir}/products.csv",
        index=False,
    )

    transactions.to_csv(
        f"{output_dir}/transactions.csv",
        index=False,
    )

    print("\nDataset generation completed. Files saved in 'data/raw' directory.")
    print("Customers:", len(customers))
    print("Products:", len(products))
    print("Transactions:", len(transactions))
    print("Fraude rate:", f"{transactions['is_fraud'].mean() * 100:.2f}%")

if __name__ == "__main__":
    main()