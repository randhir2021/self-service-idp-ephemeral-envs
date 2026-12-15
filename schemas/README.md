# Offline schema provenance

platform.schema.json is exported from the shared strict Pydantic model. Security
gates fail on drift. Tests independently validate security/bounds against JSON
Schema Draft 2020-12 and compare shared-parser rejection.

namespace-v1.json is Kubernetes 1.35.0 standalone strict schema from
https://github.com/yannh/kubernetes-json-schema at immutable commit
7464e8eb55dab7063a4e6cb6cd6e2ed19f399580. The upstream LICENSE is retained.

validatingpolicy-policies-v1.json derives the policies.kyverno.io/v1 ValidatingPolicy
schema from official Kyverno v1.20.0 install.yaml, SHA-256
 a93cbe980ce77142f6a5b2c0fdee72a2aaa7b1d0434116d2adbed1909dc9483e.
Typed objects reject unknown properties; Kubernetes metadata comes from that strict
1.35.0 schema. Original upstream license is in licenses/kyverno.txt. This schema
was independently generated/verified in the companion repository and copied as
an immutable vendored input, not fetched at validation time. There is no remote
schema fallback or ignore-missing-schemas option.
