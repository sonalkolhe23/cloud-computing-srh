# ADR 003: Data Retention, Deletion and Auditability

## Status
Proposed

Date: 2026-12-16

## Context

The platform must support tenant offboarding and deletion of eligible customer data within 30 days.

Some customer requirements introduce longer retention periods:
- SHP06 Coastline requires three years of event and spend history.
- SHP07 Helix Pharma requires seven-year retention of every event and every change to reported figures, including who/why metadata and lineage.

These requirements create a conflict between deletion commitments, contractual obligations and potential regulatory retention requirements.

## Options considered

1. Apply a universal 30-day deletion policy to all customer data. This simplifies offboarding but conflicts with longer customer retention requirements.

2. Retain all customer data for the longest requested period. This supports long-term history but unnecessarily retains data for customers without that requirement.

3. Apply tenant-specific retention policies and separate retention domains. This supports different customer obligations but requires careful lifecycle management, deletion tracking and audit controls.

4. Preserve selected records under a documented legal or contractual retention exception. This may be necessary for regulated audit records but requires explicit approval and a defined scope.

## Decision

Adopt tenant-specific retention policies with separate retention domains and an auditable deletion workflow.

- Define retention periods for raw events, processed records, derived data, exports, backups and audit records.
- Provide a deletion workflow that identifies all data belonging to a departing tenant and tracks deletion across storage and processing systems.
- Complete deletion of eligible data within 30 days and retain evidence of completion.
- Apply Coastline's three-year history requirement only to its agreed data scope.
- Design for seven-year retention of every Helix Pharma event and every reported-figure change, preserving previous and new values, timestamp, responsible identity, reason and source lineage. Confirm the exact contractual and legally required scope before production.
- Keep report versions and their source lineage so historical scorecards can be reproduced.
- Treat any exception to deletion as an explicit, legally reviewed and contractually documented retention obligation.
- Do not claim that immutable storage or legal retention automatically overrides a deletion request.

## Consequences

- Deletion: offboarding becomes a tracked process across raw, processed and derived data rather than a single database operation.
- Compliance: customer-specific retention policies must be reviewed against applicable legal and contractual obligations.
- Auditability: Helix Pharma report figures become traceable to source events, transformations and authorised changes.
- Cost: longer retention increases storage and lifecycle-management costs, which must be included in the per-shipper cost model.
- Complexity: deletion workflows must account for replicas, backups, exports, caches and downstream datasets.

## Open questions

- Obtain legal and contractual confirmation of the seven-year retention requirement, including its scope, deletion exceptions and treatment of raw events, derived records, backups and exports.
- Confirm whether the 30-day deletion commitment permits specific legal or contractual exceptions.
- Define how deletion requests interact with immutable backups and previously delivered customer exports.
- Confirm whether Coastline requires all raw events for three years or only selected historical datasets.
- Define and test evidence proving that eligible tenant data has been deleted.
