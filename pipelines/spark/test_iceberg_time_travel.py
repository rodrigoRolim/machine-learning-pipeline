
import os

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("IcebergTimeTravel")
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

table = "lake.analytics.transactions"

# Snapshot 1: original state.
print("Initial transaction count:", spark.table(table).count())

# Insert one artificial transaction.
spark.sql(f"""
    INSERT INTO {table}
    VALUES (
        'ICEBERG_TEST_001',
        'CUSTOMER_TEST',
        'PRODUCT_TEST',
        100.00,
        'credit_card',
        'BR',
        TIMESTAMP '2026-12-16 12:00:00',
        0,
        DATE '2026-12-16'
    )
""")

print("Count after insertion:", spark.table(table).count())

# Inspect the snapshot history.
print("Snapshot history:")

spark.sql(f"""
    SELECT
        committed_at,
        snapshot_id,
        operation
    FROM {table}.history
    ORDER BY committed_at
""").show(truncate=False)

# Inspect available snapshots.
snapshots = spark.sql(f"""
    SELECT snapshot_id, committed_at, operation
    FROM {table}.snapshots
    ORDER BY committed_at
""")

snapshots.show(truncate=False)

spark.stop()
