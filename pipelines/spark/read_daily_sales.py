import os

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("ReadDailySales")
    .getOrCreate()
)

hadoop_conf = spark.sparkContext._jsc.hadoopConfiguration()

hadoop_conf.set("fs.s3a.endpoint", "http://minio:9000")
hadoop_conf.set("fs.s3a.access.key", os.environ["MINIO_ROOT_USER"])
hadoop_conf.set("fs.s3a.secret.key", os.environ["MINIO_ROOT_PASSWORD"])
hadoop_conf.set("fs.s3a.path.style.access", "true")
hadoop_conf.set("fs.s3a.connection.ssl.enabled", "false")

daily_sales = spark.read.parquet(
    "s3a://sales-data/curated/daily_sales/"
)

print("Total days:", daily_sales.count())

daily_sales.printSchema()

daily_sales.show(20, truncate=False)

spark.stop()
