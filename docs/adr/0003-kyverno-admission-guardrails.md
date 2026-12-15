# ADR-0003: Independent Kyverno guardrails and offline evidence

Status: Accepted foundational offline policy; full admission installation is planned.

## Context

Developer-side validation gives fast feedback, while independent admission is
needed to constrain callers bypassing the CLI. Conflating offline validation with
installed enforcement would overstate the security boundary.

## Decision

Run actual pinned Kyverno CLI v1.20.0 tests for a foundational namespace ownership/
cost-center CEL ValidatingPolicy. Use the current v1 API and retain its upstream
strict derived schema/license. Positive, missing owner, missing cost-center and
unrelated namespace fixtures verify scoped behavior. These tests neither install
a controller nor grant a lifecycle identity. Complete ClusterPolicies for pod
security, requests/limits, storage, TTL and namespace network isolation are IDP-04.

Run native Gitleaks history/source scans, Trivy config HIGH/CRITICAL gate,
Kubeconform strict offline schemas and Kyverno tests before a PR. Missing tools or
schemas fail. Pin native release archives by version/SHA-256 and extract only the
named executable. Export drift is a failing security check. Enforce >=85% unit
coverage across all newly implemented core/CLI/operator Python code.

## Consequences

Gate success establishes only the tested source/policy contracts. Controller
fail-closed behavior, tenant identity, RBAC/admission installation, default-deny
networking, real encryption and cloud/provider compatibility need future live
tests. Metadata strings do not authenticate tenant ownership. No policy exceptions
or broad missing-schema suppression are introduced.
