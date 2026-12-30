
import os

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("InspectIcebergSnapshots")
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

print("CURRENT TABLE COUNT:")
spark.table(table).count()
print(spark.table(table).count())

print("\nSNAPSHOT HISTORY:")

spark.sql(f"""
    SELECT
        made_current_at,
        snapshot_id,
        parent_id,
        is_current_ancestor
    FROM {table}.history
    ORDER BY made_current_at
""").show(truncate=False)

print("\nSNAPSHOT DETAILS:")

spark.sql(f"""
    SELECT
        committed_at,
        snapshot_id,
        parent_id,
        operation
    FROM {table}.snapshots
    ORDER BY committed_at
""").show(truncate=False)

spark.stop()
