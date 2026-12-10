from pyspark.sql import SparkSession
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    DoubleType,
    IntegerType,
    TimestampType,
)

spark = (
    SparkSession.builder
    .appName("SalesMLPlatform")
    .master("local[*]")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

# Define the expected structure of the CSV
transaction_schema = StructType([
    StructField("transaction_id", StringType(), False),
    StructField("customer_id", StringType(), False),
    StructField("product_id", StringType(), False),
    StructField("amount", DoubleType(), False),
    StructField("payment_method", StringType(), True),
    StructField("country", StringType(), True),
    StructField("transaction_timestamp", TimestampType(), True),
    StructField("is_fraud", IntegerType(), False)
])

# Extract data
transactions = (
    spark.read
    .option("header", True)
    .option("timestampFormt", "yyyy-MM-dd'T'HH:mm:ss[.SSS][XXX]")
    .schema(transaction_schema)
    .csv("data/raw/transactions.csv")
)

print("Total transactions:", transactions.count())

transactions.printSchema()
transactions.show(5, truncate=True)

spark.stop()