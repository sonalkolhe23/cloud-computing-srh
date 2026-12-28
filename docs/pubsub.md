# Session 6: Air Events through Pub/Sub

## Architecture

Air shipment events follow the managed ingestion path:

Airline Event Generator -> App Engine Webhook -> Pub/Sub -> BigQuery

- App Engine region: europe-west3
- Webhook URL: https://cc-sonal.ey.r.appspot.com
- Pub/Sub topic: air-events
- Debug subscription: air-events-debug
- BigQuery destination: freight.air_events_raw
- Dead-letter topic: air-events-dead-letter
- Message retention: 7 days

Ocean events continue to use Kafka. The webhook accepts only AIR events.

## Webhook validation

The deployed webhook was tested with two requests:

| Event mode | HTTP status | Result |
|---|---:|---|
| AIR | 202 | Accepted and published to Pub/Sub |
| OCEAN | 400 | Rejected: OCEAN events belong on Kafka |

Health endpoint returned HTTP 200.

## BigQuery ingestion

The BigQuery table `freight.air_events_raw` was created with:

- subscription_name
- message_id
- publish_time
- attributes
- data

The initial inspection returned 401 messages and 401 distinct event IDs.

Observed event types:

| Event type | Events |
|---|---:|
| BOOKED | 119 |
| RECEIVED | 104 |
| DEPARTED | 84 |
| ARRIVED | 55 |
| DELIVERED | 35 |
| DELAYED | 4 |

The 20 most recent events showed event-to-publish delays between 39 ms and 123 ms. This measures the difference between the event timestamp and Pub/Sub publish time, not complete end-to-end processing latency.

## Duplicate event experiment

The generator was run with:

`--mode air --sink http --rate 5 --count 200 --duplicates 0.1`

The BigQuery query over the last 15 minutes returned:

| Metric | Count |
|---|---:|
| Messages | 601 |
| Unique Pub/Sub message IDs | 601 |
| Distinct business event IDs | 575 |
| Additional occurrences beyond distinct events | 26 |

The 15-minute window included earlier test and generator events, so these counts are not an isolated measurement of the 200-event run.

Pub/Sub assigns a unique message ID to each published message. It does not identify two messages as duplicates just because their payloads share the same event ID. Downstream consumers should use `event_id` for deduplication and idempotent processing.

## Replay test

The debug subscription was moved back to the previous 10 minutes using `gcloud pubsub subscriptions seek`.

Five messages were pulled successfully with `--auto-ack`. The output showed `ACK_STATUS: SUCCESS` and included shipment ordering keys.

This demonstrates how retained Pub/Sub messages can be made available again for replay.

## Pub/Sub vs Kafka for air events

Pub/Sub is a good fit for air events when the priority is a managed service, low operational effort, and direct integration with BigQuery. It avoids managing brokers and persistent disks, although usage-based charges apply for message volume, storage, and related services. Kafka offers greater control over broker configuration, partitioning, consumer groups, and retention, but requires more operational work and infrastructure management. Both support ordered processing and replay, but ordering is scoped differently: Pub/Sub uses ordering keys, while Kafka uses partitions and offsets; replay in Pub/Sub uses subscription seek and retention, while Kafka consumers can reset offsets against retained logs.

