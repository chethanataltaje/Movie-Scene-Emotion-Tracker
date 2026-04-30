import os

# ✅ (Safe even in WSL, doesn't hurt)
os.environ["HADOOP_HOME"] = "/home/cheth/hadoop"
os.environ["hadoop.home.dir"] = "/home/cheth/hadoop"

from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *

# 🚀 Create Spark Session
spark = SparkSession.builder \
    .appName("EmotionTracker") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

# 📡 Read from Kafka
df = spark.readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", "localhost:9092") \
    .option("subscribe", "movie_topic") \
    .load()

# 🔄 Convert Kafka value to string
data = df.selectExpr("CAST(value AS STRING)")

# 🧾 Define schema
schema = StructType().add("dialogue", StringType())

# 🧩 Parse JSON
parsed = data.select(from_json(col("value"), schema).alias("data")).select("data.*")

# 😊 Simple sentiment logic
def simple_sentiment(text):
    if text is None:
        return "neutral"
    text = text.lower()

    if any(w in text for w in ["love", "happy", "great", "amazing", "awesome"]):
        return "positive"
    elif any(w in text for w in ["hate", "bad", "angry", "sad", "terrible"]):
        return "negative"
    return "neutral"

sentiment_udf = udf(simple_sentiment, StringType())

# 🧠 Apply sentiment
final_df = parsed.withColumn("emotion", sentiment_udf(col("dialogue")))

# 🖥️ Console output (for debugging)
console_query = final_df.writeStream \
    .outputMode("append") \
    .format("console") \
    .start()

# 💾 File output (Linux path → IMPORTANT)
file_query = final_df.writeStream \
    .outputMode("append") \
    .format("csv") \
    .option("path", "/home/cheth/output/") \
    .option("checkpointLocation", "/home/cheth/checkpoint/") \
    .start()

# ⏳ Keep streaming alive
spark.streams.awaitAnyTermination()