# ADR-0002: Ephemeral PR intent and TTL reclamation

Status: Accepted intent contract; lifecycle implementation deferred to IDP-05.

## Context

Preview environments need bounded lifetimes and ownership to avoid forgotten
resources. Validating a label does not provide lifecycle authorization or prove
cloud teardown. PR content is untrusted and cannot grant its own permissions.

## Decision

Use ttl_hours default 24, minimum 1 and maximum 168. The future trusted lifecycle
caller will bind an authenticated tenant, exact PR identity, absolute expiry and
resource ownership before reconciliation. Do not extend TTL implicitly on PR sync.
No lifecycle API is present in IDP-01. Unknown executable/provider/secret inputs
are rejected by the shared intent model.

A future expiry label must use Kubernetes-compatible Unix seconds rather than a
colon-containing RFC3339 value; a readable UTC annotation can supplement it.
Namespace scope is not a substitute for IAM scope. RBAC cannot select namespaces
by labels, so later reaper authority needs independent admission checks and exact
UID/version ownership preconditions rather than an alleged label-scoped grant.

## Consequences

PR close, TTL expiration and off-hours hibernation need separately tested contracts
for competing writes, keep-awake decisions, dry-run defaults and asynchronous
cleanup. Source revert/namespace deletion does not prove cloud resources are gone.
Cost savings and cleanup cycle times require measurement; no estimates are emitted
as measured facts by this foundation. up-local/down-local/eval fail explicitly
until their assigned roadmap implementations exist.
