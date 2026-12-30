import os

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("WriteNewValueToTypeDevice")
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

spark.sql("""
    UPDATE lake.analytics.transactions
    SET device_type = 'desktop'
    WHERE transaction_id = 'ICEBERG_TEST_001'
""")

spark.sql("""
    SELECT transaction_id, device_type
    FROM lake.analytics.transactions
    WHERE transaction_id = 'ICEBERG_TEST_001'
""").show(truncate=False)

