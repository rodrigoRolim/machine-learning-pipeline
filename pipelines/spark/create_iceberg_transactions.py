
import os

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("CreateIcebergTransactions")
    .config(
        "spark.sql.extensions",
        "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions",
    )
    .config(
        "spark.sql.catalog.lake",
        "org.apache.iceberg.spark.SparkCatalog",
    )
    .config("spark.sql.catalog.lake.type", "hadoop")
    .config(
        "spark.sql.catalog.lake.warehouse",
        "s3a://sales-data/warehouse",
    )
    .config("spark.hadoop.fs.s3a.endpoint", "http://minio:9000")
    .config(
        "spark.hadoop.fs.s3a.access.key",
        os.environ["MINIO_ROOT_USER"],
    )
    .config(
        "spark.hadoop.fs.s3a.secret.key",
        os.environ["MINIO_ROOT_PASSWORD"],
    )
    .config("spark.hadoop.fs.s3a.path.style.access", "true")
    .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
    .getOrCreate()
)

source_path = "s3a://sales-data/processed/transactions/"

# Create an Iceberg-managed table from the existing Parquet dataset.
spark.sql(f"""
    CREATE TABLE IF NOT EXISTS lake.analytics.transactions
    USING iceberg
    AS SELECT *
    FROM parquet.`{source_path}`
""")

# Inspect the table.
print("Iceberg table created successfully!")

spark.sql("""
    DESCRIBE TABLE lake.analytics.transactions
""").show(truncate=False)

# Verify the records.
transactions = spark.table("lake.analytics.transactions")

print("Total transactions:", transactions.count())

transactions.show(5, truncate=False)

spark.stop()
