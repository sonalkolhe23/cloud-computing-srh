# V2 Platform Cost Estimate

## 1. Planning assumptions

- Region: Frankfurt (europe-west3).
- Billing period: 730 hours (30-day month).
- Platform capacity target: 25 shippers and at least 4x current event volume.
- Launch customer budget: $35/month.
- Maximum average cost at 25 shippers: $17.50 per shipper.
- Maximum total platform cost: $437.50/month.
- Dataflow streaming remains available 24/7.
- Scheduled exports and batch workloads use Cloud Run Jobs.
- Prices are indicative USD list prices, before discounts, credits and taxes.

## 2. Always-on Dataflow baseline

The default streaming worker configuration is 4 vCPUs and 15 GiB RAM.

| Component | Calculation | Monthly cost |
|---|---|---:|
| Dataflow worker vCPU | 4 x 730 x $0.069 | $201.48 |
| Dataflow worker memory | 15 x 730 x $0.003557 | $38.95 |
| Persistent disk | 30 GiB x 730 x $0.000054 | $1.18 |
| **Baseline subtotal** | | **$241.61** |

**Pricing assumption:** The architecture assumes Dataflow Streaming Engine, but the $241.61 baseline includes only the estimated worker vCPU, memory and persistent-disk costs. Streaming Engine processing charges are excluded and must be estimated separately using expected data volume. The 30 GiB disk is provisional; validate the worker disk configuration against the deployed job.
This is a one-worker planning baseline, not a production high-availability estimate. Streaming Engine usage charges, additional workers, autoscaling and other service charges are excluded.

## 3. Other V2 platform components

| Component | Cost model | Monthly estimate |
|---|---|---:|
| Pub/Sub | Publish and subscribe throughput, retention and delivery | Usage-based; validate event size and throughput |
| BigQuery | Storage, queries, scheduled transformations and reporting | Usage-based; validate scanned data and storage |
| Cloud Storage | Raw archives, lifecycle tiers, replication and retrieval | Usage-based; validate retained data volume |
| Cloud Run | APIs, alert services, scheduled jobs and exports | Usage-based; validate requests and compute |
| Streaming Engine | Processing capacity and data processed | Usage-based; not included in baseline |
| Monitoring and Logging | Metrics, dashboards, log ingestion and retention | Usage-based |
| Networking | Load balancing, internet egress and cross-region traffic | Usage-based |

Do not treat unmeasured usage-based services as zero-cost.

## 4. Budget position

| Measure | Amount |
|---|---:|
| Maximum monthly platform budget for 25 tenants | $437.50 |
| Maximum average cost per tenant | $17.50 |
| One-worker Dataflow baseline | $241.61 |
| Remaining budget for all other services | $195.89 |

The baseline consumes approximately 55.2% of the total platform budget before the other services are included.

The platform is not yet proven to meet the budget. A final decision requires measured or explicitly modelled Pub/Sub throughput, Streaming Engine usage, BigQuery queries and storage, archive retention, Cloud Run usage, monitoring, networking and multi-zone resilience.

## 5. Cost at 25 and 26 tenants

At 25 tenants, the total monthly platform cost must not exceed $437.50 to meet the average target.

The marginal cost of tenant 26 is the additional monthly infrastructure and service consumption caused by onboarding that tenant. It is not automatically equal to the average cost per tenant.

Calculate it as:

Marginal cost of tenant 26 = projected monthly cost with 26 tenants - projected monthly cost with 25 tenants.

Measure the effect on event throughput, Dataflow worker scaling, Pub/Sub delivery, BigQuery queries, storage, API requests and customer-specific workloads.

## 6. Cost controls

- Use Dataflow autoscaling with tested minimum and maximum worker limits.
- Separate priority alert processing from standard workloads.
- Apply per-tenant API quotas and workload limits.
- Use BigQuery partitioning, clustering and query-cost controls.
- Apply GCS lifecycle policies for archival data, subject to retention obligations.
- Run scheduled exports and batch jobs only when required.
- Monitor cost by service and tenant, and alert before the $437.50 platform limit is reached.
- Reassess the cost model after representative 4x-volume load tests.

## 7. Pricing sources

- Dataflow: https://cloud.google.com/dataflow/pricing
- Pub/Sub: https://cloud.google.com/pubsub/pricing
- BigQuery: https://cloud.google.com/bigquery/pricing
- Cloud Storage: https://cloud.google.com/storage/pricing
- Cloud Run: https://cloud.google.com/run/pricing

## 8. Conclusion

The always-on Dataflow baseline is approximately $241.61/month for one default streaming worker and its assumed 30 GiB disk. This leaves $195.89/month for the rest of the platform.

This is a preliminary planning estimate, not a confirmed production quote. The 25-tenant budget and 26th-tenant marginal cost remain subject to workload measurements, resilience configuration and a full pricing calculation.
