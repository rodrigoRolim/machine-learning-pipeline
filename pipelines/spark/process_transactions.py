from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    avg,
    col,
    count,
    sum,
    to_date,
    when,
)
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    DoubleType,
    IntegerType,
    TimestampType,
)

spark = (
    SparkSession.builder
    .appName("SalesMLPlatform")
    .master("local[*]")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

# Define the expected structure of the CSV
transaction_schema = StructType([
    StructField("transaction_id", StringType(), False),
    StructField("customer_id", StringType(), False),
    StructField("product_id", StringType(), False),
    StructField("amount", DoubleType(), False),
    StructField("payment_method", StringType(), True),
    StructField("country", StringType(), True),
    StructField("transaction_timestamp", TimestampType(), True),
    StructField("is_fraud", IntegerType(), False)
])

# Extract data: Read raw CSV transactions.
transactions = (
    spark.read
    .option("header", True)
    .option("timestampFormt", "yyyy-MM-dd'T'HH:mm:ss[.SSS][XXX]")
    .schema(transaction_schema)
    .csv("data/raw/transactions.csv")
)

# 4. Data quality validation: Identify valid and rejected transactions.
required_columns = [
    "transaction_id",
    "customer_id",
    "product_id",
    "amount",
    "transaction_timestamp",
    "is_fraud",
]

valid_condition = (
    col("amount").isNotNull()
    & (col("amount") >= 0)
    & col("transaction_timestamp").isNotNull()
    & col("is_fraud").isin(0, 1)
)

for column in required_columns:
    valid_condition = valid_condition & col(column).isNotNull()

valid_transactions = transactions.filter(valid_condition)
rejected_transactions = transactions.filter(~valid_condition)

print("Total records:", transactions.count())
print("Valid records:", valid_transactions.count())
print("Rejected records:", rejected_transactions.count())

# 5. Transform: Create additional analytical columns, such as transaction date.
transformed_transactions = valid_transactions.withColumn(
    "transaction_date",
    to_date(col("transaction_timestamp"))
)

# 6. Aggregate daily sales: Calculate daily revenue, transaction counts, averages and fraud counts.
daily_sales = (
    transformed_transactions
    .groupBy("transaction_date")
    .agg(
        count("*").alias("total_transactions"),
        sum("amount").alias("total_revenue"),
        avg("amount").alias("average_transaction_value"),
        sum(
            when(col("is_fraud") == 1, 1).otherwise(0)
        ).alias("fraudulent_transactions"),
    )
    .orderBy("transaction_date")
)

print("\nExecution plan:")
daily_sales.explain(mode="formatted")
# 7. Save dataset as Parquet/load/store: Save processed datasets in Parquet format.
(
    transformed_transactions.write
    .mode("overwrite")
    .parquet("data/processed/transactions")
)

(
    rejected_transactions.write
    .mode("overwrite")
    .parquet("data/processed/rejected_transactions")
)

(
    daily_sales.write
    .mode("overwrite")
    .parquet("data/processed/daily_sales")
)

# 8. Display results
print("\nDaily sales:")
daily_sales.show(10, truncate=False)

print("\nPipeline completed successfully!")

print("\nReading processed transactions from Parquet:")

processed = spark.read.parquet(
    "data/processed/transactions"
)

processed.printSchema()
processed.show(5, truncate=False)

print("\nReading daily sales from Parquet:")

daily = spark.read.parquet(
    "data/processed/daily_sales"
)

daily.show(5, truncate=False)

spark.stop()
