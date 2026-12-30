import os

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("IcebergTimeTravelQuery")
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
        os.environ["MINIO_ROOT_PASSWORD"]
    )
    .config("spark.hadoop.fs.s3a.path.style.access", "true")
    .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
    .getOrCreate()
)

table = "lake.analytics.transactions"

original_snapshot_id = 6586844024873089293

# Query the current table
current_count = spark.table(table).count()

# Query the historical snapshot.
historical_df = spark.sql(f"""
    SELECT *
    FROM {table}
    VERSION AS OF {original_snapshot_id}
""")

historical_count = historical_df.count()

print("Current table count:", current_count)
print("Historical table count:", historical_count)

print("\nHistorical transactions:")
historical_df.show(5, truncate=False)

spark.stop()
