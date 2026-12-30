from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("ReadTransactionsFromMinIO")
    .getOrCreate()
)

hadoop_conf = spark.sparkContext._jsc.hadoopConfiguration()

hadoop_conf.set("fs.s3a.endpoint", "http://minio:9000")
hadoop_conf.set("fs.s3a.access.key", __import__("os").environ["MINIO_ROOT_USER"])
hadoop_conf.set("fs.s3a.secret.key", __import__("os").environ["MINIO_ROOT_PASSWORD"])
hadoop_conf.set("fs.s3a.path.style.access", "true")
hadoop_conf.set("fs.s3a.connection.ssl.enabled", "false")

transactions = spark.read.parquet(
    "s3a://sales-data/processed/transactions/"
)

print("Total transactions:", transactions.count())

transactions.printSchema()

transactions.show(5, truncate=False)

spark.stop()
