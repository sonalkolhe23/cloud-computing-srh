# ADR 002: Enforce Strict Multi-Tenant Data Isolation

## Status
Proposed

Date: 2026-12-16

## Context

The platform must scale from one shipper to 25 shippers without exposing one customer's shipments, rates, operational data or results to another.

Isolation must apply across ingestion, processing, storage, APIs, dashboards, exports and operational access.

A tenant identifier alone is insufficient if customers can manipulate it in requests or queries.

## Options considered

1. Shared infrastructure with enforced tenant boundaries: authenticated tenant identity, tenant-aware processing, BigQuery row-level security, authorised views, GCS access controls and API authorisation.

2. Dedicated infrastructure per shipper: separate projects, databases and processing resources for every customer. Stronger physical separation, but higher operational complexity and cost.

3. Shared tables without enforced isolation: rely on application queries to filter tenant records. This does not meet the required security guarantees.

## Decision

Adopt shared infrastructure with defence-in-depth tenant isolation.

- Derive tenant identity from authenticated credentials and trusted ingestion configuration.
- Never trust a tenant identifier supplied directly by an unauthorised customer request.
- Enforce BigQuery row-level security and authorised views.
- Apply tenant-aware authorisation to APIs, dashboards and exports.
- Restrict GCS access using tenant-specific storage boundaries and IAM.
- Use separate service identities and tightly restricted access for sensitive customer workloads.
- Apply tenant-level quotas and audit access to customer data.
- Consider dedicated infrastructure where contractual or regulatory requirements cannot be met through shared isolation.

## Consequences

- Security: independent controls reduce the risk of cross-tenant data exposure.
- Scalability: new shippers can be onboarded through configuration rather than infrastructure redesign.
- Cost: shared infrastructure supports the target average cost of $17.50 per shipper.
- Complexity: identity propagation, access policies and automated isolation tests become mandatory.
- Validation: negative access tests must prove that one tenant cannot retrieve another tenant's data through any customer-facing interface.
