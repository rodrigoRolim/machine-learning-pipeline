import os

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("InspectTheNewSnapshot")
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
        "s3a://sales-data/warehouse"
    )
    .config("spark.hadoop.fs.s3a.endpoint", "http://minio:9000")
    .config(
        "spark.hadoop.fs.s3a.access.key",
        os.environ["MINIO_ROOT_USER"]
    )
    .config(
        "spark.hadoop.fs.s3a.secret.key",
        os.environ["MINIO_ROOT_PASSWORD"]
    )
    .config("spark.hadoop.fs.s3a.path.style.access", "true")
    .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
    .getOrCreate()
)

# spark.sql("""
#     SELECT
#         transaction_id,
#         device_type
#     FROM lake.analytics.transactions
#     VERSION AS OF 5851294173418640307
#     WHERE transaction_id = 'ICEBERG_TEST_001'
# """).show(truncate=False)

# spark.sql("""
#     SELECT
#         transaction_id,
#         device_type
#     FROM lake.analytics.transactions
#     WHERE transaction_id = 'ICEBERG_TEST_001'
# """).show(truncate=False)

# spark.sql("""
#     SELECT transaction_id, amount
#     FROM lake.analytics.transactions
#     VERSION AS OF 5851294173418640307
#     WHERE transaction_id = 'ICEBERG_TEST_001'
# """).show(truncate=False)

# spark.sql("""
#     DESCRIBE TABLE lake.analytics.transactions
#     VERSION AS OF 5851294173418640307
# """).show(truncate=False)

# historical_df = spark.sql("""
#     SELECT *
#     FROM lake.analytics.transactions
#     VERSION AS OF 5851294173418640307
# """)

# print("Historical schema:")
# historical_df.printSchema()

# print("Current schema:")
# spark.table("lake.analytics.transactions").printSchema()

# spark.sql("""
#     ALTER TABLE lake.analytics.transactions
#     RENAME COLUMN device_type TO customer_device
# """)

# spark.table("lake.analytics.transactions").printSchema()

# spark.sql("""
#     SELECT
#         transaction_id,
#         customer_device
#     FROM lake.analytics.transactions
#     WHERE transaction_id = 'ICEBERG_TEST_001'
# """).show(truncate=False)

# historical_df = spark.sql("""
#     SELECT *
#     FROM lake.analytics.transactions
#     VERSION AS OF 5851294173418640307
# """)

# print("Historical schema:")
# historical_df.printSchema()

# print("Current schema:")
# spark.table("lake.analytics.transactions").printSchema()

# spark.sql("""
#     ALTER TABLE lake.analytics.transactions
#     DROP COLUMN customer_device
# """)
# spark.table("lake.analytics.transactions").printSchema()

# spark.sql("""
#     SELECT
#         committed_at,
#         snapshot_id,
#         parent_id,
#         operation
#     FROM lake.analytics.transactions.snapshots
#     ORDER BY committed_at
# """).show(truncate=False)

# spark.sql("""
#     SELECT
#         timestamp,
#         file,
#         latest_snapshot_id,
#         latest_schema_id
#     FROM lake.analytics.transactions.metadata_log_entries
#     ORDER BY timestamp
# """).show(truncate=False)

metadata_path = (
    "s3a://sales-data/warehouse/analytics/"
    "transactions/metadata/v7.metadata.json"
)

metadata_df = (
    spark.read
    .option("multiLine", "true")
    .json(metadata_path)
)

metadata_df.printSchema()

metadata_df.select("schemas").show(
    truncate=False,
    vertical=True
)

metadata_df.select(
    "current-schema-id",
    "last-column-id",
    "schemas.schema-id"
).show(truncate=False)