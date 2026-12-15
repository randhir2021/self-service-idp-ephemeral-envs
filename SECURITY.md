# Security boundaries

IDP-01 reads local synthetic intent and exports schema; it has no Kubernetes,
GitHub-write or cloud credentials/client. Treat YAML, model output and repository
content as untrusted. Parsing rejects coercion, aliases, duplicate keys, unknown
fields and unsafe tags, and CLI errors do not echo payloads. Valid owner/cost-center
strings do not authenticate a caller or authorize tenancy.

Storage flags and image digests are validation requirements, not proof of actual
cloud encryption, registry provenance or a running service. The baseline Kyverno
CEL policy is tested offline; cluster admission enforcement is not installed.
Later policy/controller integration must establish independent authorization,
namespace boundaries and explicit operator-owned lifecycle authority.

Never commit credentials, kubeconfigs, environment files, local state or real data.
Use an isolated local environment. Gitleaks scans source/history; only generated
.venv/.tools/.cache/.git paths are excluded, not project source or test fixtures.
Tool archives are version/SHA-256 pinned; strict schemas are checked in with no
remote/missing-schema fallback. Bootstrap needs network access; security gates
reuse cached checks and fail on HIGH/CRITICAL configuration findings.

Submit a private security report through the repository owner's GitHub contact;
do not include exploit credentials or sensitive data in public issues.
