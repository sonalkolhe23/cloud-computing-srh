# Session 8 — One Table, Two Ways

## Objective

Compare two approaches for calculating daily carrier reliability from ocean shipment events:

- **Lambda (batch):** Apache Spark on Dataproc processes the raw GCS archive.
- **Kappa (stream/replay):** Apache Beam on Dataflow processes events replayed from Kafka.

Both approaches use the same `reliability.sql` business logic to calculate carrier reliability per arrival date.

## Lambda implementation

The Spark batch job reads the raw JSON archive from GCS, normalizes schema versions, filters ocean events, and calculates reliability.

Output table:

`cc-sonal.freight.carrier_reliability_batch`

The batch job completed successfully and produced 18 rows covering six carriers across three dates: 2026-12-11, 2026-12-14, and 2026-12-15.

## Kappa implementation

The Dataflow replay pipeline reads the Kafka `ocean-events` topic from the earliest available offsets and writes processed events to:

`cc-sonal.freight.replay_events`

The replay job was submitted and processed events, but it was cancelled before the complete replay finished.

At the last checkpoint, the replay table contained:

- Total rows: 191,402
- Unique event IDs: 191,402

The stream reliability table was built from the available replay records:

`cc-sonal.freight.carrier_reliability_stream`

## Comparison results

The comparison uses a full outer join on carrier and arrival date.

- **2026-12-11:** All six carriers match between batch and stream.
- **2026-12-14:** All six carriers match between batch and stream.
- **2026-12-15:** Stream results contain fewer arrivals for all six carriers.

The 15 December comparison:

| Carrier | Batch arrivals | Stream arrivals | Batch on-time share | Stream on-time share |
|---|---:|---:|---:|---:|
| ATL | 3,016 | 2,444 | 0.166 | 0.172 |
| BLC | 3,057 | 2,446 | 0.323 | 0.336 |
| HRZ | 2,968 | 2,383 | 1.000 | 1.000 |
| KST | 2,941 | 2,392 | 0.588 | 0.599 |
| NWL | 2,814 | 2,265 | 0.775 | 0.774 |
| ORS | 2,976 | 2,430 | 0.443 | 0.447 |

## Findings

The matching results for 11 and 14 December demonstrate that the two processing approaches produce consistent reliability metrics for those dates.

The 15 December results are incomplete because the replay job was cancelled before consuming the full Kafka history. The lower stream arrival counts and differences in on-time share should therefore not be interpreted as a difference in business logic or processing architecture.

The replay table was preserved, and no second replay was appended to it during this comparison.

## Limitations and follow-up

A complete replay is required before claiming equivalence across all dates.

For a safe rerun, use a separate staging destination and validate event IDs before merging new replay results into the existing `replay_events` table. Do not blindly append a second replay because the existing table uses append-based writes.

## Resources

- Batch output: `cc-sonal.freight.carrier_reliability_batch`
- Replay events: `cc-sonal.freight.replay_events`
- Stream output: `cc-sonal.freight.carrier_reliability_stream`
- Shared SQL: `reliability.sql`
- Comparison SQL: `compare.sql`
