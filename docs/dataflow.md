# Session 7: Apache Beam and Dataflow

## Overview

This session implements a streaming pipeline that combines OCEAN events from
Kafka and AIR events from Google Cloud Pub/Sub, processes them with Apache Beam,
and writes the results to BigQuery and Google Cloud Storage.

## Pipeline architecture

1. **OCEAN source:** Read events from the Kafka `ocean-events` topic on GKE.
2. **AIR source:** Read events from the `air-events-dataflow` Pub/Sub subscription.
3. **Raw archive:** Preserve incoming messages in JSONL files in the
   `gs://cc-sonal-raw/events/` bucket, organized into five-minute windows.
4. **Parsing and validation:** Decode JSON and reject malformed events or
   events that do not contain the required fields.
5. **Deduplication:** Use `event_id` as the deduplication key, with a
   ten-minute processing-time deduplication period.
6. **Live events:** Write valid, deduplicated events to
   `freight.live_events` in BigQuery.
7. **Departures:** Filter `DEPARTED` events, group them by port in
   five-minute event-time windows, and write aggregates to
   `freight.departures_by_port`.
8. **Live status:** Use the `freight.live_status` view to expose the latest
   event for each shipment.

## Transformation implementation

The three implemented functions in `pipeline/transforms.py` are:

- `parse_event`: Handles malformed JSON and invalid event structures by
  returning `None` instead of raising an exception.
- `event_timestamp`: Uses the event's `event_time` as its timestamp rather
  than the current processing time.
- `dedupe_key`: Uses `event_id` so duplicate events share the same key.

Validation: `python -m pytest tests -q` completed with **13 passing tests**.

The local file pipeline also completed successfully. It archived all 403
input lines, including malformed records, and produced 383 valid live rows.

## Cloud deployment and verification

The streaming Dataflow job `freight-live` was deployed in `europe-west3`
using one `e2-standard-2` worker.

Verification results:

- BigQuery `freight.live_events` contained 11,430 OCEAN events and 300 AIR
  events in the observed query.
- BigQuery `freight.departures_by_port` contained 1,302 aggregated departures
  across 14 ports.
- The latest recorded departure window was 2026-12-14 16:55 UTC.
- GCS raw JSONL archive files were present and their contents were inspected.

## Observed freshness

A BigQuery freshness query measured the age of the latest event in each mode:

| Mode | Latest event time (UTC) | Seconds behind |
|---|---|---:|
| AIR | 2026-12-14 16:57:18 | 970 |
| OCEAN | 2026-12-14 17:13:24 | 4 |

These are point-in-time observations, not a guaranteed service-level target.
The AIR test batch had finished producing events, while OCEAN events were
still arriving.

## Potential customer improvement

Introduce monitoring and alerting for per-source event freshness. This would
help distinguish an inactive source from a delayed or unhealthy ingestion
pipeline and make freshness visible to downstream users.
