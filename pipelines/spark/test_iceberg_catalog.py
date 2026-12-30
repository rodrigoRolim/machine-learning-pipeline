
import os

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("IcebergCatalogTest")

    # Enable Iceberg SQL extensions.
    .config(
        "spark.sql.extensions",
        "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions",
    )

    # Register the Iceberg catalog.
    .config(
        "spark.sql.catalog.lake",
        "org.apache.iceberg.spark.SparkCatalog",
    )
    .config("spark.sql.catalog.lake.type", "hadoop")
    .config(
        "spark.sql.catalog.lake.warehouse",
        "s3a://sales-data/warehouse",
    )

    # MinIO / S3A configuration.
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

# Create a namespace in the Iceberg catalog.
spark.sql("CREATE NAMESPACE IF NOT EXISTS lake.analytics")

# List namespaces to verify the catalog.
spark.sql("SHOW NAMESPACES IN lake").show(truncate=False)

print("Iceberg catalog successfully connected to MinIO!")

spark.stop()
