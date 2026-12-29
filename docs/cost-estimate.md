# Brightwave Platform Cost Estimate

## 1. Scope and assumptions

This document separates observed Google Cloud workshop expenditure from
the indicative monthly cost of the proposed production platform.

The launch customer, Brightwave Electronics (SHP03), has a stated budget
of $35 per month. The proposed shared platform targets 25 shippers, with
an average platform cost target of $17.50 per shipper per month, giving
a maximum shared-platform budget of $437.50 per month.

The production planning model assumes a 30-day month (730 hours) and
continuous availability of the streaming platform.

## 2. Observed Google Cloud expenditure

Billing report period: 16 November–16 December 2026.

The following figures are usage costs shown before savings and credits.

| Service | Observed expenditure | Description |
|---|---:|---|
| Compute Engine | €74.90 | Compute resources used during workshops |
| Kubernetes Engine | €48.49 | GKE cluster and Kubernetes infrastructure |
| Networking | €6.20 | Network-related charges |
| Cloud Monitoring | €5.99 | Monitoring dashboards and alerting |
| Cloud Dataflow | €0.46 | Apache Beam / Dataflow pipeline |
| BigQuery | €0.01 | Storage and queries |
| Cloud Storage | €0.00 | No usage charge shown in this export |
| Cloud Pub/Sub | €0.00 | No usage charge shown in this export |
| Dataproc | Not listed | No charge shown in this export |
| App Engine | Not listed | No charge shown in this export |
| **Total** | **€136.05** | **Observed workshop expenditure** |

These figures represent workshop usage, not the cost of operating the
proposed production platform continuously. Workshop resources were
not necessarily running throughout the billing period. A service not
listed or showing zero expenditure must not be interpreted as having
zero production cost.

## 3. Indicative always-on Dataflow baseline

The recovered V2 planning estimate assumes one Dataflow streaming worker
with 4 vCPUs, 15 GiB RAM and an assumed 30 GiB persistent disk.

| Component | Calculation | Monthly estimate |
|---|---|---:|
| Worker vCPU | 4 × 730 × $0.069 | $201.48 |
| Worker memory | 15 × 730 × $0.003557 | $38.95 |
| Persistent disk | 30 GiB × 730 × $0.000054 | $1.18 |
| **Baseline subtotal** | | **$241.61** |

This is a preliminary one-worker planning baseline, not a production
high-availability estimate. It excludes additional workers, autoscaling,
Streaming Engine usage charges and other platform services.

## 4. Other production cost components

| Component | Main cost drivers | Estimate status |
|---|---|---|
| Pub/Sub | Message volume, size, retention and delivery | Usage-based; requires measurement |
| BigQuery | Storage, scanned data, queries and transformations | Usage-based; requires measurement |
| Cloud Storage | Archives, retained data, replication and retrieval | Usage-based; requires measurement |
| Cloud Run | API requests, compute, jobs and exports | Usage-based; requires measurement |
| Streaming Engine | Processing capacity and data processed | Not included in baseline |
| Monitoring and Logging | Metrics, log ingestion and retention | Usage-based; requires measurement |
| Networking | Load balancing, internet egress and cross-region traffic | Usage-based; requires measurement |

Unknown usage-based costs are not treated as zero. A complete production
total cannot responsibly be calculated until representative workload
volumes, retention requirements and resilience configuration are known.

## 5. Budget assessment

| Measure | Amount |
|---|---:|
| Maximum shared-platform budget for 25 tenants | $437.50/month |
| Target average cost per tenant | $17.50/month |
| One-worker Dataflow baseline | $241.61/month |
| Remaining budget for all other services | $195.89/month |

The Dataflow baseline consumes approximately 55.2% of the shared-platform
budget before other services and high-availability requirements are
included.

The proposed platform has therefore **not yet been demonstrated to meet
the $437.50 monthly budget**. This requires a complete cost model based
on measured or explicitly modelled service usage and resilience costs.

The $35 Brightwave customer budget is a customer-specific constraint;
it should not be confused with the total shared-platform budget.

## 6. Cost at 25 and 26 tenants

The average-cost target at 25 tenants is $17.50 per tenant per month,
equivalent to a maximum shared-platform cost of $437.50 per month.

The marginal cost of the 26th tenant is:

Marginal cost = projected monthly cost at 26 tenants
              - projected monthly cost at 25 tenants

It is not automatically equal to the average cost per tenant. The
calculation must account for additional event throughput, Dataflow
scaling, Pub/Sub delivery, BigQuery queries, storage, API requests and
customer-specific workloads.

## 7. Cost-control measures

- Configure and load-test Dataflow autoscaling limits.
- Separate priority alerts from standard event processing.
- Apply per-tenant API quotas and workload limits.
- Use BigQuery partitioning, clustering and query-cost controls.
- Apply Cloud Storage lifecycle policies without violating retention
  obligations.
- Run scheduled exports and batch workloads only when required.
- Monitor service and tenant costs and alert before budget thresholds
  are exceeded.
- Reassess the estimate after representative four-times-volume tests
  and multi-zone resilience validation.

## 8. Pricing references

- Dataflow: https://cloud.google.com/dataflow/pricing
- Pub/Sub: https://cloud.google.com/pubsub/pricing
- BigQuery: https://cloud.google.com/bigquery/pricing
- Cloud Storage: https://cloud.google.com/storage/pricing
- Cloud Run: https://cloud.google.com/run/pricing

Prices and actual charges should be checked against the selected region,
billing account, workload and applicable discounts before deployment.

## 9. Conclusion

The observed workshop expenditure was €136.05 for the stated billing
period. It is historical usage evidence, not a production monthly quote.

The recovered V2 estimate gives an indicative $241.61 monthly baseline
for one Dataflow worker and its assumed disk configuration. This leaves
$195.89 within the proposed shared-platform budget for all other
services, before accounting for omitted charges and production resilience.

The budget, high-availability cost and marginal cost of the 26th tenant
remain to be validated through representative workload measurements
and a complete pricing calculation.

## Updated actual billing evidence (16 November–16 December 2026)

| Service | Gross usage |
|---|---:|
| Compute Engine | €76.35 |
| Kubernetes Engine | €51.37 |
| Networking | €6.50 |
| Cloud Monitoring | €6.05 |
| Cloud Dataflow | €0.46 |
| Cloud Storage | €0.06 |
| BigQuery | €0.02 |
| Cloud Pub/Sub | €0.00 |
| **Total** | **€140.81** |

Billing Reports displayed €0.00 net cost and €140.82 in savings.
The one-cent difference is retained as displayed.

Cloud Storage overview: 126.434 MB across five buckets containing
2,645 objects, with an average object size of 48.948 KiB.
Eight buckets were listed in the project inventory.
