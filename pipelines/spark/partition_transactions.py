from pyspark.sql import SparkSession
from pyspark.sql.functions import col

spark = (
    SparkSession.builder
    .appName("PartitionTransactions")
    .master("local[*]")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

# 1. Read the existing processed transactions
transactions = spark.read.parquet(
    "data/processed/transactions"
)

# 2. Write the data partitioned by payment method
(
    transactions.write
    .mode("overwrite")
    .partitionBy("payment_method")
    .parquet("data/processed/transactions_by_payment_method")
)

# 3. Read the partitioned dataset
partitioned_transactions = spark.read.parquet(
    "data/processed/transactions_by_payment_method"
)

# 4. Filter for one payment method
pix_transactions = (
    partitioned_transactions
    .filter(col("payment_method") == "pix")
    .select("transaction_id", "amount")
)

# 5. Inspect the physical execution plan
pix_transactions.explain(mode="formatted")

# 6. Display the result
pix_transactions.show(10, truncate=False)

spark.stop()
