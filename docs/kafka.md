# Session 5 – Kafka on GKE

## 1. Topic configuration

Topic: `ocean-events`

- Partitions: 3
- Replication factor: 3
- Retention: 30 days (`2592000000` ms)
- Minimum in-sync replicas: 2

The topic uses three partitions and replicates each partition across all
three Kafka brokers.

## 2. Consumer groups and lag

Two independent consumer groups were created:

- `ops-dashboard`: consumed 50 messages.
- `exec-report`: consumed 20 messages.

Each group maintains its own committed offsets. Both groups can consume
the same topic independently.

The `ops-dashboard` group initially had these offsets:

| Partition | Current offset | Log-end offset | Lag |
|---|---:|---:|---:|
| 0 | 0 | 281 | 281 |
| 1 | 0 | 367 | 367 |
| 2 | 50 | 455 | 405 |

After 30 seconds, while the producer continued publishing:

| Partition | Current offset | Log-end offset | Lag |
|---|---:|---:|---:|
| 0 | 0 | 357 | 357 |
| 1 | 0 | 470 | 470 |
| 2 | 50 | 562 | 512 |

This demonstrates how consumer lag increases when messages are produced
but the consumer group does not advance its offsets.

## 3. Partition ordering

The producer publishes shipment events using shipment IDs as message keys.
Kafka routes records with the same key to the same partition.

Ordering is guaranteed within a partition, not globally across all
partitions. This allows events for a shipment to retain their order while
different shipments are distributed across partitions.

## 4. Broker failure and recovery

Before the failure, all three brokers (0, 1, 2) were in the ISR for every
partition.

After deleting broker pod `freight-dual-1`, the topic reported:

| Partition | Leader during failure | ISR during failure |
|---|---:|---|
| 0 | 2 | 2, 0 |
| 1 | 2 | 2, 0 |
| 2 | 0 | 0, 2 |

Partition 0 elected broker 2 as its new leader. Partitions 1 and 2
retained their existing leaders.

All partitions retained two in-sync replicas, meeting the configured
minimum ISR of 2.

Kubernetes recreated `freight-dual-1`. After recovery, all three brokers
returned to the ISR:

| Partition | Leader after recovery | ISR after recovery |
|---|---:|---|
| 0 | 1 | 0, 1, 2 |
| 1 | 2 | 0, 1, 2 |
| 2 | 0 | 0, 1, 2 |

This demonstrates Kafka's leader failover and replica recovery behaviour.

## 5. Consumer offset reset and replay

The `ops-dashboard` consumer group was reset using `--to-earliest`.

The reset command returned:

| Partition | New offset |
|---|---:|
| 0 | 0 |
| 1 | 0 |
| 2 | 0 |

The subsequent group description confirmed all three current offsets
were zero:

| Partition | Current offset | Log-end offset | Lag |
|---|---:|---:|---:|
| 0 | 0 | 731 | 731 |
| 1 | 0 | 813 | 813 |
| 2 | 0 | 902 | 902 |

The reset changes the consumer group's offsets, not the messages stored
in Kafka. The group can therefore replay retained messages from the
beginning. The `exec-report` group is unaffected.
