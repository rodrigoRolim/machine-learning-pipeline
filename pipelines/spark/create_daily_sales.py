import os

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    avg,
    col,
    count,
    sum as spark_sum,
    to_date,
)

spark = (
    SparkSession.builder
    .appName("CreateDailySales")
    .getOrCreate()
)

# configure MinIO access
hadoop_conf = spark.sparkContext._jsc.hadoopConfiguration()

hadoop_conf.set("fs.s3a.endpoint", "http://minio:9000")
hadoop_conf.set("fs.s3a.access.key", os.environ["MINIO_ROOT_USER"])
hadoop_conf.set("fs.s3a.secret.key", os.environ["MINIO_ROOT_PASSWORD"])
hadoop_conf.set("fs.s3a.path.style.access", "true")
hadoop_conf.set("fs.s3a.connection.ssl.enabled", "false")

# Read processed transactions from MinIO
transactions = spark.read.parquet(
    "s3a://sales-data/processed/transactions"
)

# Extract the transaction date.
transactions = transactions.withColumn(
    "transaction_date",
    to_date(col("transaction_timestamp")),
)

# Aggregate transactions by day
daily_sales = (
    transactions
    .groupBy("transaction_date")
    .agg(
        count("*").alias("total_transactions"),
        spark_sum("amount").alias("total_revenue"),
        avg("amount").alias("average_transaction_value"),
        spark_sum("is_fraud").alias("fraudulent_transactions"),
    )
    .withColumn(
        "fraud_rate",
        col("fraudulent_transactions") /
        col("total_transactions") * 100
    )
    .orderBy("transaction_date")
)

# Write curated dataset to MinIO.
daily_sales.write \
    .mode("overwrite") \
    .parquet("s3a://sales-data/curated/daily_sales")

print("Daily sales dataset created successfully!")

spark.stop()