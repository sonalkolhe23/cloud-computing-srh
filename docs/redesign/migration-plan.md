# V2 Platform Migration Plan

## 1. Migration objectives

Migrate the existing Brightwave-focused Lambda platform to the V2 multi-tenant architecture without disrupting existing customer workloads or losing historical shipment data.

The migration will use incremental stages, parallel validation, controlled customer cutovers and explicit rollback gates.

No existing Kafka, GKE, BigQuery or Cloud Storage resources will be removed until their replacement has been validated and approved.

## 2. Stage 0 — Baseline and safeguards

- Inventory all existing GKE, Kafka, Pub/Sub, Dataflow, BigQuery, GCS and App Engine resources.
- Record current event volumes, schemas, processing latency, data freshness and customer-specific service levels.
- Capture current infrastructure costs and establish the cost baseline.
- Verify that existing shipment data and raw archives can be restored from backups.
- Document resource ownership, dependencies, service accounts and network access.
- Preserve existing resources throughout migration; do not delete or recreate production storage.
- Define measurable go/no-go criteria before changing production traffic.

## 3. Stage 1 — Platform foundation

- Establish isolated dev, staging and production environments.
- Move Terraform state to a centrally managed GCS backend with versioning, access controls and state recovery.
- Configure GitHub Actions with Workload Identity Federation instead of long-lived service-account keys.
- Create dedicated service accounts with least-privilege IAM permissions.
- Implement the tenant registry and trusted tenant identity propagation.
- Add automated tenant-isolation, authorization and infrastructure policy tests.
- Centralize secrets, audit logging and production access controls.
- Require reviewed pull requests and successful CI/CD checks for all production changes.

## 4. Stage 2 — Parallel event ingestion

- Provision the target Pub/Sub topics, subscriptions and dead-letter queues.
- Deploy the Dataflow streaming pipeline for validation, deduplication and enrichment.
- Keep the existing Kafka pipeline operational during parallel testing.
- Dual-publish or replay representative events into the target pipeline.
- Use stable event identifiers and idempotent processing to prevent duplicate records.
- Compare Kafka and Dataflow outputs for event counts, schema fields, duplicates, processing latency and data freshness.
- Test retry behaviour, malformed events, dead-letter handling and recovery from temporary outages.
- Do not redirect production traffic until reconciliation meets agreed acceptance thresholds.

## 5. Stage 3 — Data migration and tenant isolation

- Establish versioned schemas and trusted tenant mappings for all incoming and historical records.
- Preserve raw event archives in GCS and migrate curated datasets into the target BigQuery structure.
- Apply BigQuery row-level security and authorized views for tenant-scoped access.
- Enforce tenant-specific access boundaries for APIs, dashboards, exports and storage.
- Run negative isolation tests to prove that one tenant cannot access another tenant data.
- Reconcile source and target row counts, event identifiers, checksums and key business metrics.
- Validate retention policies, deletion workflows and audit lineage for migrated data.
- Obtain security and data-owner approval before enabling customer access to migrated datasets.

## 6. Stage 4 — Controlled customer migration

- Select a low-risk pilot tenant and validate the complete ingestion-to-reporting workflow.
- Migrate the pilot tenant first, verify its data, access controls, exports and service levels, then obtain approval.
- Migrate remaining tenants in controlled waves, with tenant-specific acceptance checks.
- Preserve Brightwave launch confidentiality and its priority alert path throughout its migration.
- Validate Greenleaf sensor alerts, Vertex ocean-and-air workflows and Alpine SFTP delivery independently.
- Validate Nordic ETA outputs and reproducible scorecards, Coastline dashboards and history, and Helix audit lineage.
- Monitor latency, errors, freshness, cost and tenant isolation after each cutover.
- Keep the previous processing path available until each wave passes its rollback window.

## 7. Stage 5 — Final cutover and legacy retirement

- Confirm all 25 tenants have completed migration and passed their acceptance checks.
- Verify event reconciliation, historical data completeness, tenant isolation and retention controls.
- Complete multi-zone failover and regional disaster-recovery tests.
- Confirm availability, recovery objectives, alert delivery and cost targets against measured results.
- Obtain engineering, security and customer-owner approval for final cutover.
- Retire legacy Kafka consumers, producers and obsolete processing jobs only after successful cutover.
- Preserve required historical data and audit evidence; do not remove persistent storage until retention and deletion obligations are verified.
- Keep a documented rollback path and responsible owner throughout the agreed stabilization period.

## 8. Rollback strategy and go/no-go gates

- Stop the cutover if tenant-isolation tests fail, data reconciliation is outside tolerance, or customer service levels regress.
- Route affected workloads back to the last validated processing path using the documented traffic-switch procedure.
- Preserve both source and target data during rollback; do not delete or overwrite records to force reconciliation.
- Restore from verified backups if data loss or corruption is detected, and record the incident and recovery actions.
- Require engineering and security approval before restarting a failed migration stage.

## 9. Final acceptance criteria

- Support 25 onboarded tenants and at least four times the current event volume.
- Demonstrate strict tenant isolation across APIs, tables, dashboards, storage and exports.
- Demonstrate the approved deletion workflow and tenant-specific retention requirements.
- Meet 99.5% monthly availability and survive a single-zone failure.
- Demonstrate regional recovery with an RPO of no more than one hour and a documented RTO.
- Meet the average monthly cost target of $17.50 per tenant or less across 25 tenants, and report the marginal cost of tenant 26.
- Verify customer-specific freshness, alerting, reporting, export and audit requirements.
- Confirm production changes are delivered through reviewed pull requests and automated pipelines.
- Publish operational runbooks, escalation ownership and disaster-recovery procedures.
