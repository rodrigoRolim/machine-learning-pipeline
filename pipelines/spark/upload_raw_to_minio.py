
import os

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("UploadRawDataToMinIO")
    .getOrCreate()
)

hadoop_conf = spark.sparkContext._jsc.hadoopConfiguration()

hadoop_conf.set("fs.s3a.endpoint", "http://minio:9000")
hadoop_conf.set("fs.s3a.access.key", os.environ["MINIO_ROOT_USER"])
hadoop_conf.set("fs.s3a.secret.key", os.environ["MINIO_ROOT_PASSWORD"])
hadoop_conf.set("fs.s3a.path.style.access", "true")
hadoop_conf.set("fs.s3a.connection.ssl.enabled", "false")

jvm = spark.sparkContext._jvm

local_path = "/opt/project/data/raw/transactions.csv"

destination = "s3a://sales-data/raw/transactions/transactions.csv"

# Open the local file using Python.
with open(local_path, "rb") as local_file:

    # Create the destination object in MinIO.
    output_path = jvm.org.apache.hadoop.fs.Path(destination)

    minio_fs = jvm.org.apache.hadoop.fs.FileSystem.get(
        jvm.java.net.URI("s3a://sales-data/"),
        hadoop_conf,
    )

    output_stream = minio_fs.create(output_path, True)

    try:
        buffer = bytearray(1024 * 1024)

        while True:
            bytes_read = local_file.readinto(buffer)

            if not bytes_read:
                break

            output_stream.write(buffer, 0, bytes_read)

    finally:
        output_stream.close()

print("Raw CSV successfully uploaded to MinIO!")

spark.stop()
