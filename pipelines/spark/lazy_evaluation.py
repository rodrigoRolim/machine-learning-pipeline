from pyspark.sql import SparkSession
from pyspark.sql.functions import col

spark = (
    SparkSession.builder
    .appName("SparkLazyEvaluation")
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

print("\nStep 1: Creating transformation")

high_value_transactions = transactions.filter(
    col("amount") > 1000
)

print("\nStep 2: Transformation created")
print("No count or show has been requested yet.")

print("\nStep 3: Execution plan")
high_value_transactions.explain()

print("\nStep 4: Triggering execution")
print("High-value transaction count:", high_value_transactions.count())

spark.stop()