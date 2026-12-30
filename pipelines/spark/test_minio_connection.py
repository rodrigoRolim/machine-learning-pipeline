import os

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("MinIOConnectionTest")
    .getOrCreate()
)

hadoop_conf = spark.sparkContext._jsc.hadoopConfiguration()

hadoop_conf.set("fs.s3a.endpoint", "http://minio:9000")
hadoop_conf.set("fs.s3a.access.key", os.environ["MINIO_ROOT_USER"])
hadoop_conf.set("fs.s3a.secret.key", os.environ["MINIO_ROOT_PASSWORD"])
hadoop_conf.set("fs.s3a.path.style.access", "true")
hadoop_conf.set("fs.s3a.connection.ssl.enabled", "false")
hadoop_conf.set("fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")

# List objects in the sales-data bucket
jvm = spark.sparkContext._jvm

uri = jvm.java.net.URI("s3a://sales-data/")
bucket_path = jvm.org.apache.hadoop.fs.Path("/")

filesystem = jvm.org.apache.hadoop.fs.FileSystem.get(
  uri,
  hadoop_conf,
)

for status in filesystem.listStatus(bucket_path):
    print(status.getPath()).toString()

print("Successfully connected to MinIO")

spark.stop()