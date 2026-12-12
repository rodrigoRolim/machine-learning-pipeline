from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    avg,
    col,
    count,
    sum,
)
from pyspark.sql.types import DecimalType

spark = (
    SparkSession.builder
    .appName("PaymentAnalytics")
    .master("local[*]")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

# 1. Read processed transactions
transactions = spark.read.parquet(
    "data/processed/transactions"
)

transactions = transactions.withColumn(
    "amount",
    col("amount").cast(DecimalType(12, 2))
)

# 2. Cache because we will reuse this DataFrame
transactions.cache()

# 3. Calculate metrics by payment method
payment_analytics = (
    transactions
    .groupBy("payment_method")
    .agg(
        count("*").alias("total_transactions"),
        sum("amount").alias("total_revenue"),
        avg("amount").alias("average_transaction_value"),
        sum(
            col("is_fraud")
        ).alias("fraudulent_transactions"),
        (
            sum(col("is_fraud")) / count("*") * 100
        ).alias("fraud_rate")
    )
    .orderBy(col("total_revenue").desc())
)

# 4. Display results
payment_analytics.show(truncate=False)

# 5. Save results
payment_analytics.write \
    .mode("overwrite") \
    .parquet("data/processed/payment_analytics")

transactions.unpersist()

spark.stop()
