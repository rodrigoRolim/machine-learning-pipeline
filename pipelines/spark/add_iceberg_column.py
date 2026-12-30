import os

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("AddIcebergColumn")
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

# source_path = "s3a://sales-data/processed/transactions/"

# spark.sql("""
#     ALTER TABLE lake.analytics.transactions
#     ADD COLUMN device_type STRING
# """)

spark.sql("""
    DESCRIBE TABLE lake.analytics.transactions
""").show(truncate=False)

spark.sql("""
    SELECT
        transaction_id,
        amount,
        device_type
    FROM lake.analytics.transactions
    LIMIT 10
""").show(truncate=False)

spark.stop()

