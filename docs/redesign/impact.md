# V2 Redesign — Impact Analysis

## 1. Objective

Evolve the existing Brightwave-focused Lambda platform into a multi-tenant freight intelligence platform serving 25 shippers over the next six months.

The design retains the existing streaming and batch processing capabilities while introducing tenant isolation, controlled retention, resilience, customer APIs and operational automation.

The current platform includes Kafka on GKE for ocean events, Pub/Sub for air events, Dataflow, Cloud Storage, BigQuery, Dataproc, App Engine and Terraform-managed infrastructure.

## 2. Platform-wide requirements

| ID | Requirement | Architectural impact | Decision | Priority |
|---|---|---|---|---|
| G01 | Serve 25 shippers and approximately 4x today's event volume | Ingestion, processing capacity, storage, analytics and monitoring must scale horizontally | Change: standardise event contracts and make processing autoscalable | P0 |
| G02 | Strict isolation between shippers | Authentication, ingestion, storage, BigQuery, APIs, exports and dashboards require tenant-aware authorization | Add: tenant identity and authorization enforced at every access boundary | P0 |
| G03 | Delete a departing shipper's data everywhere within 30 days | Raw archives, processed tables, exports, caches, backups and derived datasets need a discoverable deletion workflow | Add: tenant data inventory, deletion orchestration, verification and audit evidence | P0 |
| G04 | Routine onboarding, including shipper 25 | Tenant configuration, access, ingestion, quotas, dashboards and billing must be repeatable | Add: configuration-driven onboarding and automated provisioning | P1 |
| G05 | Average cost no greater than $17.50 per shipper per month across 25 shippers | Shared and tenant-specific costs must be measured separately; workloads need quotas and cost controls | Change: serverless-first processing, pre-aggregation and per-tenant cost attribution | P0 |
| G06 | Show the monthly cost of shipper 26 | Cost model must distinguish marginal from shared capacity costs | Add: marginal-cost calculation and scaling thresholds | P1 |
| G07 | 99.5% monthly availability for the operations view | Production services and dependencies must tolerate a zone failure | Change: multi-zone deployment and service health monitoring | P0 |
| G08 | A single-zone failure must not take down the platform | Current zonal GKE design is insufficient | Change: regional compute and managed services with multi-zone availability | P0 |
| G09 | Regional failure must cause at most one hour of data loss | Cross-region recovery, durable event retention, replication and replay are required | Add: documented RPO <= 1 hour and tested regional recovery | P0 |
| G10 | Separate development, staging and production environments | Independent configuration, credentials, data boundaries and deployment controls | Add: isolated GCP environments | P1 |
| G11 | All production changes through pull requests and pipelines, including Terraform | CI/CD, approval gates, remote state and controlled identities required | Change: GitHub Actions, Workload Identity Federation and remote Terraform state | P0 |
| G12 | Any engineer can respond to a 3 a.m. alert | Monitoring, alert ownership, runbooks and escalation paths required | Add: operational runbooks and on-call procedures | P1 |
| G13 | Authenticated shipment-status and carrier-reliability API | API gateway or equivalent authentication, authorization, quotas and tenant-scoped queries | Add: authenticated Cloud Run API services | P1 |
| G14 | One shipper's API usage must not slow down others | Per-tenant quotas, rate limits, concurrency controls and workload isolation | Add: tenant-level resource and request controls | P1 |
| G15 | Daily carrier benchmarks by lane | Cross-tenant aggregation and scheduled benchmark publication | Add: daily benchmark processing and published aggregate tables | P2 |
| G16 | Benchmarks must not reveal individual shippers on sparse lanes | Minimum cohort size, suppression and protection against differencing | Add: privacy checks; suppress unsafe benchmarks | P0 |

## 3. Customer-specific requirements

| Customer | Requirement | Architectural impact | Decision | Priority |
|---|---|---|---|---|
| SHP01 Alpine Outdoor | $15 per month and one-hour freshness | Lower-cost processing profile and relaxed latency | Change: scheduled batch processing; stop unnecessary continuous processing for Alpine | P1 |
| SHP01 Alpine Outdoor | Two weekly rail CSV feeds delivered through SFTP | Secure file ingestion, validation, deduplication and late-file handling | Add: scheduled Cloud Run Job for SFTP ingestion | P1 |
| SHP02 Nordic Home | Daily predicted arrival date for every open container | Prediction pipeline, feature generation, confidence and freshness metadata | Add: daily ETA prediction job and prediction history | P2 |
| SHP02 Nordic Home | Report accuracy of last month's predictions | Persist prediction snapshots and compare against actual arrivals | Add: monthly model evaluation and accuracy reporting | P2 |
| SHP02 Nordic Home | Quarterly carrier scorecard that never changes after sending | Reproducible snapshots, versioned calculations and immutable delivery records | Add: versioned quarterly scorecard generation | P1 |
| SHP03 Brightwave Electronics | 20x air traffic for 48 hours around launches | Burst capacity, priority processing and alert-path isolation | Change: autoscaling and dedicated priority processing | P0 |
| SHP03 Brightwave Electronics | Delay alerts within two minutes during launches | Low-latency event processing and notification delivery | Change: priority alert pipeline with end-to-end latency monitoring | P0 |
| SHP03 Brightwave Electronics | Only five named customer people can see secret launch shipments; company staff excluded except on-call emergency access | Stronger data boundary, named-user authorization, emergency access and audit trail | Add: restricted launch-data access and audited break-glass workflow | P0 |
| SHP04 Greenleaf Foods | Temperature reading every minute while containers are at sea; alert within 60 seconds | High-frequency sensor ingestion, event-time processing and low-latency notifications | Add: dedicated sensor stream and priority threshold alerts | P0 |
| SHP04 Greenleaf Foods | Retain temperature readings for one year | High-volume time-series storage and retention policies | Add: one-year sensor retention and lifecycle management | P1 |
| SHP04 Greenleaf Foods | Notify destination warehouse within five minutes when vessel is over 12 hours late | Vessel ETA enrichment, warehouse mapping and targeted notifications | Add: scheduled or event-triggered delay evaluation and warehouse routing | P1 |
| SHP05 Vertex Auto Parts | Daily ocean shipments at risk, with alternative air lanes | Join ocean and air data and calculate replacement options | Add: daily cross-modal risk and alternative-lane pipeline | P2 |
| SHP05 Vertex Auto Parts | Nightly open-shipment status file delivered to its SFTP server | Tenant-specific export, format validation, secure delivery and retries | Add: scheduled SFTP export with versioned customer schema | P1 |
| SHP06 Coastline Fashion | 40 merchandisers, hourly spend and reliability dashboards, no budget increase | Pre-aggregated datasets, query controls and user access management | Change: hourly materialisation and dashboard query budgets | P1 |
| SHP06 Coastline Fashion | Three years of event and spend history | Long-term storage, partitioning and lifecycle tiers | Add: three-year retention with cost-efficient storage | P1 |
| SHP07 Helix Pharma | Seven-year retention of every event and every change to reported figures | Immutable records, audit logs, lineage and controlled report versions | Add: dedicated compliance archive and report-change audit trail | P0 |
| SHP07 Helix Pharma | Named on-call acknowledgement within ten minutes, with escalation | On-call rota, acknowledgement tracking, escalation timers and audit records | Add: escalation workflow with acknowledgement evidence | P0 |

## 4. Conflicting requirements and decisions

### Conflict 1 — Deletion within 30 days versus long-term retention

The platform-wide requirement says a departing shipper's data must be deleted everywhere within 30 days. Coastline requires three years of history, while Helix requires seven years of event and reporting-change records.

These requirements cannot be treated as universally compatible.

**Decision:** Implement tenant-aware retention and deletion policies. Before production, obtain legal and contractual clarification on whether Helix's seven-year retention is a binding exception to deletion requests. If it is, the contract must explicitly define the exception and the data covered. Do not promise deletion where a legal retention obligation prevents it.

The deletion workflow must cover raw objects, analytical tables, derived data, exports, caches and backups. It must record completion evidence and exceptions.

### Conflict 2 — Benchmark usefulness versus shipper privacy

A benchmark on a lane with one or two contributing shippers can reveal an individual shipper's performance.

**Decision:** Suppress benchmarks unless a minimum cohort and event-volume threshold are met. Start with at least five distinct contributing shippers per benchmark group, then validate the threshold with a privacy review. Prevent differencing attacks through repeated queries and overlapping groups.

### Conflict 3 — Availability and resilience versus the cost target

Multi-zone compute, cross-region recovery, replication and high availability add cost. The average monthly target is $17.50 per shipper, or $437.50 across 25 shippers.

**Decision:** Prioritise highly available managed services and stateless serverless workloads. Use a warm recovery design where acceptable, with tested restoration and replay. Cost the regional recovery configuration explicitly before claiming the target is achievable.

### Conflict 4 — Brightwave confidentiality versus emergency operational access

Brightwave says only five named customer people may see launch shipments, and nobody at the company may see them except the on-call person when something goes wrong.

**Decision:** Restrict normal access to the five named users. Provide a separate, time-limited, audited emergency access process for the designated on-call role. Every activation must record identity, reason, time and accessed resources.

### Conflict 5 — Shared processing efficiency versus tenant workload interference

Shared infrastructure reduces average cost but creates a risk that a high-volume tenant affects other shippers.

**Decision:** Use per-tenant quotas, priority queues or subscriptions, concurrency controls and workload monitoring. Brightwave launch bursts must not starve standard processing or Greenleaf's time-critical temperature alerts.

## 5. Priority summary

- **P0 — Security and contractual foundations:** tenant isolation, deletion and retention policy, confidentiality, critical alert paths, privacy-safe benchmarking, availability and disaster recovery.
- **P1 — Platform operations and customer integrations:** onboarding automation, CI/CD, remote Terraform state, APIs, quotas, SFTP integrations, dashboards and long-term storage.
- **P2 — Advanced intelligence:** ETA predictions, cross-modal risk recommendations and market benchmark expansion after privacy controls are proven.

Priorities describe implementation order, not permission to ignore lower-priority contractual requirements. Customer commitments must be agreed before onboarding.

## 6. Assumptions and open decisions

1. The four-times event-volume estimate is a planning input; actual per-tenant and peak traffic distributions still need measurement.
2. The $17.50 average cost is a hard target for the 25-shipper platform, including shared and tenant-specific infrastructure.
3. The 26th shipper's marginal cost must be calculated separately from the average cost.
4. The legal basis and scope of Helix's seven-year retention must be confirmed.
5. The minimum benchmark cohort and sample size require a privacy review.
6. Regional recovery must be tested against an explicit recovery time objective as well as the one-hour recovery point objective.
7. Customer-specific service-level targets and alert delivery guarantees must be measured end to end.
