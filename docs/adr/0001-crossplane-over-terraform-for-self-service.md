# ADR-0001: Crossplane for developer self-service

Status: Accepted for IDP-01 foundation; provisioning remains planned.

## Context

Developers need a small declarative contract for Day-0/Day-1 environments that can
pair with the companion AIOps Day-2 reference. Exposing arbitrary Terraform modules
or raw Kubernetes/credentials would undermine the intended golden path.

## Decision

Choose Crossplane XRDs/compositions as the target reconciliation interface, with a
single Pydantic v2 source of truth in packages/idp_core. Export its JSON Schema;
the CLI calls that same parser. Require owner/cost-center, bounded lifetime and
replicas, immutable runtime image and non-disableable storage security properties.
Reject extra keys, unsafe/ambiguous YAML and scalar coercion. Metadata validation
is syntax checking; trusted caller authentication/authorization is separate work.

Do not implement cloud clients or pretend rendering provisions infrastructure.
IDP-01 validates intent only. IDP-03 must prove actual composition rendering against
strict provider schemas; subsequent integration must prove real reconciliation.

## Consequences

Crossplane controllers/providers expand trusted authority and must be separately
installed with scoped credentials and explicit target ownership. Terraform remains
a reasonable operator substrate; developers need not choose an infrastructure engine.
No managed services, credentials, encryption or availability were exercised here.

The planned $0-cloud local loop needs an emulator capability qualification gate.
Current LocalStack licensing excludes RDS/ElastiCache from Hobby and requires
Hobby authentication; do not create paid subscriptions/trials or silently replace
unsupported services with mocks. IDP-02 must report exact supported capabilities,
version/license requirements and remaining gaps before claiming an end-to-end loop.
Source: https://docs.localstack.cloud/aws/licensing/
