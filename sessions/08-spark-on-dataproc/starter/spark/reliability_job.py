"""The Lambda batch path: carrier reliability from the raw archive, with Spark.

Submitted to your Dataproc cluster by ../run-batch.sh. Two modes:

  --explore   print what's in the archive, and stop
  (default)   run reliability.sql over it and write the result to BigQuery
"""

import argparse
import os

from pyspark import SparkFiles
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

parser = argparse.ArgumentParser()
parser.add_argument("--archive", required=True, help="gs://<project>-raw/events/")
parser.add_argument("--table", required=True, help="<project>.freight.carrier_reliability_batch")
parser.add_argument("--explore", action="store_true")
args = parser.parse_args()

spark = SparkSession.builder.appName("carrier-reliability").getOrCreate()

# Every file in the archive, one JSON message per line.
raw = spark.read.json(args.archive)

if args.explore:
    print("\n=== The columns Spark found in the archive ===")
    raw.printSchema()
    print(f"=== {raw.count()} messages ===")
    raw.groupBy("mode", "event_type").count().orderBy("mode", "event_type").show(30, truncate=False)
    spark.stop()
    raise SystemExit

# Normalize both supported event schema versions.
normalized = (
    raw
    .withColumn("carrier", F.coalesce(F.col("carrier"), F.col("carrier_code")))
    .withColumn("event_time", F.coalesce(F.col("event_time"), F.col("occurred_at")))
)

# Ocean only: the replay reads Kafka, which only carries ocean events.
normalized.where("mode = 'OCEAN'").createOrReplaceTempView("events")

# --files puts the query next to the driver; SparkFiles is the fallback.
sql_path = (
    "reliability.sql"
    if os.path.exists("reliability.sql")
    else SparkFiles.get("reliability.sql")
)

with open(sql_path) as f:
    result = spark.sql(f.read())

# Nothing has run yet: Spark has only built a plan.
print("\n=== The plan ===")
result.explain()

# Write the result to BigQuery.
(result.write.format("bigquery")
    .option("table", args.table)
    .option("writeMethod", "direct")
    .mode("overwrite")
    .save())

print(f"\n=== Wrote {result.count()} rows to {args.table} ===")
result.orderBy("carrier", "arrival_date").show(50, truncate=False)
spark.stop()
