# Freight Intelligence Platform — V2

## 1. Architecture objective

Evolve the Brightwave-focused Lambda platform into a secure multi-tenant platform for 25 shippers and approximately four times current event volume.

Retain streaming and batch processing while standardising ingestion, tenant security, storage, customer services and operations.

## 2. High-level architecture

```mermaid
flowchart TB
    subgraph sources["CUSTOMER DATA SOURCES"]
        A["Air shipment events"]
        B["Ocean shipment events"]
        C["Temperature sensors"]
        D["Rail CSV / SFTP"]
        E["ERP / SFTP"]
        F["Bookings and schedules"]
    end
    subgraph ingestion["INGESTION"]
        P["Pub/Sub: standard events"]
        Q["Pub/Sub: priority alerts"]
        R["Pub/Sub: sensor events"]
        S["Cloud Run Jobs: SFTP and scheduled imports"]
    end
    subgraph processing["PROCESSING"]
        T["Dataflow: validation, deduplication and enrichment"]
        U["Priority alert processing"]
        V["Cloud Run Jobs: predictions and exports"]
    end
    A --> P
    B --> P
    C --> R
    D --> S
    E --> S
    F --> S
    P --> T
    Q --> U
    R --> T
    S --> T
    T --> U
    T --> V
    subgraph storage["DATA STORAGE"]
        W["GCS: raw immutable event archive"]
        X["BigQuery: tenant-isolated Silver and Gold"]
        Y["BigQuery: aggregate benchmarks"]
        Z["Versioned reports and audit records"]
    end
    subgraph services["CUSTOMER SERVICES"]
        AA["Cloud Run: authenticated APIs"]
        AB["Customer dashboards"]
        AC["SFTP exports and ETA predictions"]
        AD["Priority alerts and notifications"]
    end
    T --> W
    T --> X
    X --> Y
    X --> Z
    X --> AA
    X --> AB
    V --> AC
    U --> AD
```

## 3. Tenant isolation and security

- Every event receives a tenant identity from an authenticated ingestion source. Never trust a tenant ID supplied freely by a customer request.
- Enforce tenant-level access through authenticated APIs, BigQuery row-level security, authorised views and service-account IAM.
- Keep customer-specific raw data under controlled GCS prefixes or dedicated storage boundaries.
- Apply tenant-aware quotas and workload limits so one shipper cannot exhaust shared processing or query capacity.
- Brightwave launch data uses restricted identities, five named customer users, audit logging and time-limited on-call break-glass access.
- Aggregate benchmarks must suppress low-participation groups and prevent inference through repeated or differenced queries.

### Data deletion

- Provide a tenant offboarding workflow that tracks deletion across raw archives, BigQuery tables, derived outputs, caches and customer exports.
- Complete eligible deletion requests within 30 days and retain evidence of completion.
- Resolve contractual and legal retention exceptions before promising deletion: Coastline requests three years of history and Helix Pharma requires seven-year retention of every event and every change to reported figures.
- Separate retention domains and obtain legal approval for any records that cannot be deleted within 30 days.

## 4. Availability and disaster recovery

- Deploy critical services across multiple zones so a single-zone failure does not interrupt the platform.
- Target monthly availability of 99.5% for each customer-facing service.
- Use health checks, autoscaling, retries, dead-letter queues and monitored recovery procedures.
- Define a regional recovery design for GCS archives, BigQuery data and application services.
- Replicate or back up critical data so regional failure results in no more than one hour of data loss (RPO <= 1 hour).
- Define and test a recovery time objective (RTO) for each critical service before production launch.
- Maintain documented failover, restore and reconciliation runbooks and test them regularly.

## 5. Environments and delivery

- Maintain separate development, staging and production environments with independent resources and access controls.
- Manage infrastructure through Terraform and application changes through reviewed pull requests and CI/CD pipelines.
- Use GitHub Actions with Workload Identity Federation rather than long-lived service-account keys.
- Store Terraform state in a centrally managed remote GCS backend with versioning, restricted IAM and state locking.
- Prohibit routine manual production changes; emergency changes must be recorded and reconciled back into Terraform.
- Require automated tests, security checks and staging validation before production deployment.

## 6. Customer-specific workload design

- SHP01 Alpine Outdoor: weekly Monday SFTP CSV exports for the two contracted lanes. Use scheduled Cloud Run Jobs and a one-hour freshness target.
- SHP02 Nordic Home: daily predicted ETAs for open containers and previous-month accuracy. Store quarterly carrier/lane scorecards as immutable, versioned outputs with reproducible inputs.
- SHP03 Brightwave: isolate launch traffic through a priority alert path. During 48-hour launch windows, scale processing to handle 20x air traffic and deliver launch-lane delay alerts within two minutes.
- SHP04 Greenleaf: ingest minute-level temperature readings, retain them for one year and alert the warehouse within 60 seconds when readings leave safe limits. Notify the destination warehouse within five minutes when a vessel is more than 12 hours late.
- SHP05 Vertex: calculate daily ocean late-risk lists and alternative air lanes. Produce nightly open-shipment status files through SFTP and version ERP schemas with one month notice.
- SHP06 Coastline: provide hourly self-service spend and reliability dashboards for 40 merchandisers. Retain three years of event and spend history using cost-aware storage and query strategies.
- SHP07 Helix Pharma: retain every event for seven years and preserve every reported figure change with previous and new values, who/why metadata and source lineage, and implement named on-call acknowledgement within ten minutes with escalation.

## 7. Monitoring and operational controls

- Monitor ingestion freshness, processing lag, failed events, alert delivery latency, API availability and tenant-level resource consumption.
- Create service-level dashboards and alerts for the 99.5% availability target and customer-specific freshness and notification objectives.
- Track monthly platform spend and cost per active shipper against the $437.50 total platform target for 25 shippers.
- Maintain incident ownership, escalation contacts, customer communication procedures and tested recovery runbooks.

## 8. Scaling and cost model

- Design onboarding as a repeatable tenant configuration workflow covering identity, access policies, quotas, ingestion routes, retention rules and customer exports.
- Scale shared processing horizontally while enforcing per-tenant quotas and workload isolation.
- Use partitioned and clustered BigQuery tables, pre-aggregated dashboard data and lifecycle-managed storage to control costs.
- Keep standard and priority workloads logically separated so launch traffic and sensor alerts receive their required processing priority.
- At 25 shippers, the average monthly platform cost must not exceed $17.50 per shipper, or $437.50 total.
- Calculate the 26th shipper marginal cost from incremental compute, storage, network, query and support consumption rather than dividing total cost by 26.
- Validate all estimates against current regional pricing and measured workload assumptions before committing to the budget.

## 9. Open decisions and assumptions

- Confirm the regional architecture, replication configuration, RTO and recovery test objectives.
- Validate whether the 30-day deletion commitment can coexist with contractual and legally required three-year and seven-year retention.
- Confirm benchmark aggregation thresholds and protections against inference from repeated queries.
- Load-test 4x platform volume and Brightwave 20x launch traffic independently.
- Validate the $17.50 per-shipper target with a detailed service-level cost model.
- Confirm customer-specific alert destinations, SFTP credentials, named access lists and escalation contacts.
