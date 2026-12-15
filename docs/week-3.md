# Week 3 — Lakehouse, Lambda and Kappa

## 1. Overview

This week, I implemented and compared two approaches for processing freight event data: Lambda and Kappa architectures. I then built a Databricks lakehouse using a Bronze, Silver and Gold architecture and trained machine learning models to predict shipment delays.

## 2. Lambda vs Kappa — Session 8

### Lambda architecture — Spark batch processing

- Used Apache Spark on Google Cloud Dataproc.
- Read historical freight events from the Google Cloud Storage raw archive.
- Calculated daily carrier reliability.
- Stored results in BigQuery table `carrier_reliability_batch`.
- Produced 18 records across six carriers and three dates.

### Kappa architecture — Dataflow streaming and Kafka replay

- Used Apache Beam and Google Cloud Dataflow.
- Read freight events from Kafka.
- Replayed historical events into BigQuery table `replay_events`.
- Calculated carrier reliability in `carrier_reliability_stream`.
- The replay produced 191,402 unique events before the Dataflow job was cancelled.

### Comparison

The Spark batch and Dataflow replay results matched for 11 and 14 December.

The 15 December Kappa results were incomplete because the replay job was cancelled before processing all available events. For example, ATL had 3,016 arrivals in the batch result but 2,444 in the stream result.

This demonstrated that both architectures can calculate the same business metric, but completeness of processing is essential when comparing results.

## 3. Databricks Lakehouse — Session 9

I created a Databricks Personal workspace and uploaded three exported files into the Unity Catalog volume:

`/Volumes/workspace/default/freight`

### Bronze layer

- Ingested the raw compressed JSON archive.
- Created the Delta table `bronze_events`.
- Total records: 223,141.
- Identified both event schema versions:
  - Version 1: `event_time`, `carrier`
  - Version 2: `occurred_at`, `carrier_code`

### Silver layer

- Normalized the two event schema versions.
- Filtered incomplete records and retained OCEAN events.
- Deduplicated records using `event_id`.
- Created `silver_events`.

Validation results:
- Bronze records: 223,141
- Silver records: 219,226
- Unique event IDs: 219,226
- Null event IDs: 0

### Gold layer

Created `gold_carrier_reliability` using the same carrier reliability calculation used in the previous Spark batch exercise.

The Gold table contained 18 records across six carriers and three dates.

The Databricks Gold results matched the Spark batch results exactly.

### Delta Lake Time Travel

I intentionally overwrote the Silver table with ATL-only records, reducing it to 43,427 rows.

I inspected the Delta history and restored version 1, recovering the validated Silver table with all 219,226 records.

This demonstrated how Delta Lake time travel supports data recovery after accidental overwrites.

## 4. Machine Learning and MLflow

The ML task was to predict whether an ocean shipment would be delayed using information available at booking time.

Dataset:
- 27,707 shipments
- Approximately 46% delayed

I trained two Logistic Regression models and recorded their experiments in MLflow.

| Metric | Lane only | Lane + carrier |
|---|---:|---:|
| Test accuracy | 54.4% | 74.0% |
| Balanced accuracy | 50.0% | 74.3% |
| Always-on-time baseline | 54.4% | 54.4% |

The lane-only model performed approximately at the baseline. Adding carrier information improved test accuracy to 74.0% and balanced accuracy to 74.3%.

However, the carrier-enhanced model requires the carrier to be known before making a prediction. Therefore, it is more useful for estimating shipment risk after carrier selection than for helping a shipper choose a carrier before booking.

A future model could compare candidate carriers by scoring the same shipment and route with each carrier as an input.

## 5. Where a Lakehouse Fits the Launch Customer

A Databricks lakehouse can be useful when the launch customer needs to combine historical freight data, structured analytics, machine learning and large-scale data processing in one environment.

Potential benefits include:

- Centralized storage and governance through Unity Catalog.
- Bronze, Silver and Gold data organization.
- Reproducible transformations using Delta tables.
- Historical recovery through Delta Lake time travel.
- Integration of analytics and machine learning through MLflow.

However, a lakehouse may introduce additional platform complexity and costs. It may not be necessary for a launch customer with relatively small data volumes, simple reporting requirements or strict low-latency operational needs.

For the initial launch, the existing Kafka, Dataflow and BigQuery architecture may be sufficient for operational event processing and reporting. Databricks could be introduced when historical analytics, advanced machine learning and unified data governance justify the additional platform.

## 6. Conclusion

This week demonstrated how Lambda and Kappa architectures can support freight analytics, how a Databricks lakehouse organizes raw and refined data, and how MLflow records machine learning experiments.

The most important findings were:

1. Spark batch and Databricks Gold produced matching carrier reliability results.
2. Complete stream replay is necessary for a fair Lambda versus Kappa comparison.
3. Delta Lake time travel successfully restored an overwritten table.
4. Adding carrier information improved shipment delay prediction substantially, although it limits when the model can be used.

The next step is to evaluate production readiness, operational costs and the appropriate architecture for the launch customer.
