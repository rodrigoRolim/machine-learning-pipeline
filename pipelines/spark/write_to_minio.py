import os

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("WriteTransactionsToMinIO")
    .getOrCreate()
)

hadoop_conf = spark.sparkContext._jsc.hadoopConfiguration()

hadoop_conf.set("fs.s3a.endpoint", "http://minio:9000")
hadoop_conf.set("fs.s3a.access.key", os.environ["MINIO_ROOT_USER"])
hadoop_conf.set("fs.s3a.secret.key", os.environ["MINIO_ROOT_PASSWORD"])
hadoop_conf.set("fs.s3a.path.style.access", "true")
hadoop_conf.set("fs.s3a.connetion.ssl.enabled", "false")

# Read locally processed parquet data.
transactions = spark.read.parquet(
    "data/processed/transactions"
)

# Write Parquet files to MinIO
transactions.write \
    .mode("overwrite") \
    .parquet("s3a://sales-data/processed/transactions/")

print("Transactions successfully written to MinIO!")

spark.stop()
