from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("InspectPartitions")
    .master("local[*]")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

transactions = (
    spark.read
    .option("header", True)
    .option("inferSchema", True)
    .csv("data/raw/transactions.csv")
)

transactions = transactions.repartition(4)

print("Number of partitions:", transactions.rdd.getNumPartitions())

partition_counts = (
    transactions
    .rdd
    .mapPartitions(lambda rows: [sum(1 for _ in rows)])
    .collect()
)

print("Records per partition:", partition_counts)

print("Default parallelism:", spark.sparkContext.defaultParallelism)
import os

print("Available CPU cores:", os.cpu_count())
print(
    "Spark default parallelism:",
    spark.sparkContext.defaultParallelism
)
print(
    "Available processors:",
    spark.sparkContext._jsc.sc().getExecutorMemoryStatus().size()
)
spark.stop()
