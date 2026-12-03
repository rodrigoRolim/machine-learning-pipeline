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

def generate_producst():
    products = []

    for _ in range(NUM_PRODUCTS):
        products.append({
            "product_id": str(uuid.uuid4()),
            "name": fake.word().capitalize(),
            "category": random.choice(PRODUCT_CATEGORIES),
            "price": round(random.uniform(10, 2000), 2)
        })

    return pd.DataFrame(products)

