# Self-Service IDP & Ephemeral Environments

A developer-intent counterpart to [Platform AIOps Control Plane](https://github.com/randhir2021/platform-aiops-control-plane).
Developers describe a service once; the target platform composes compliant environments,
while the companion project demonstrates read-only triage and reviewed delivery.

**IDP-01 delivers validation and offline verification only.** No KinD cluster,
LocalStack instance, Crossplane provider, Argo application, cloud resource or reaper
has been installed by this repository. This is not production-ready.

## Working today

- `idp validate platform.yaml`: strict shared Pydantic v2 contract, bounded safe YAML,
  immutable images, required owner/cost-center and storage security invariants.
- `idp schema`: authoritative JSON Schema for editor/automation integration.
- Real native Gitleaks, Trivy configuration, strict offline Kubeconform and Kyverno tests.
- Unit gates enforcing at least 85% coverage across core, CLI and operator tooling.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip install --no-deps -e .
make bootstrap
make lint security test
idp validate platform.yaml
idp schema
```

On Windows use `.venv\Scripts\python.exe` for installation and bootstrap, then:

```powershell
./scripts/local-windows.ps1 -Targets @('lint','security','test')
./.venv/Scripts/idp.exe validate platform.yaml
```

Bootstrap downloads checksum-pinned official x86-64 Linux/Windows validators and
prepares misconfiguration checks. Later security gates use local checked-in schemas
and cached checks; missing tools/schemas fail. Use GNU Make/Git Bash on Windows.
The checked-in example image digest is **synthetic validation-only input**, never a
claim that the image exists or can run. Replace it with a reviewed real digest before
any future deployment. Schema drift fails `make security`; regenerate with
`python -m cli.main schema > schemas/platform.schema.json` using UTF-8 output.

## Developer contract

`platform.yaml` contains `service`, `owner`, `cost_center`, `runtime.image` and
`runtime.replicas` (default 2, range 1–10), `ttl_hours` (default 24, range 1–168),
and optional `postgres`, `redis`, `s3` objects. Omit storage objects when unnecessary.
Postgres/Redis/S3 encryption cannot be disabled; Redis transit encryption, S3 privacy
and versioning are mandatory. Security flags accept actual booleans only, not 0/1 or
strings. Postgres storage is 20–100GiB. Unknown fields are rejected at every level.
Credentials, commands, provider endpoints and arbitrary metadata are not inputs.
JSON Schema is editor feedback; the shared parser remains authoritative. JSON Schema
integer semantics accept numerically integral values such as 1.0, while the strict
Python/YAML parser additionally rejects float tokens for integer fields.

Names and metadata are syntax-validated, **not authenticated tenant authority**.
A later trusted caller must bind owner/cost-center to identity and authorization.
Input is UTF-8, capped at 64KiB; duplicate/non-string keys, aliases, anchors, unsafe
YAML tags and multiple documents fail without reflecting file contents in CLI errors.

## Architecture and delivery boundary

```mermaid
C4Context
  title Developer intent to reviewed platform lifecycle
  Person(developer, "Developer", "Declares platform.yaml")
  System(idp, "Self-service IDP", "IDP-01: schema, CLI validation and offline gates")
  System_Ext(gitops, "Reviewed GitOps", "Future ArgoCD ApplicationSets")
  System_Ext(control, "Local control plane", "Future KinD, Crossplane, Kyverno and qualified emulators")
  System_Ext(aiops, "AIOps control plane", "Companion read-only triage and reviewed canaries")
  Rel(developer, idp, "Validates bounded intent")
  Rel(idp, gitops, "Future reviewed environment proposals")
  Rel(gitops, control, "Future approved reconciliation")
  Rel(control, aiops, "Future scoped telemetry")
```

[ADR-0001](docs/adr/0001-crossplane-over-terraform-for-self-service.md),
[ADR-0002](docs/adr/0002-ephemeral-pr-environments-and-ttl-reclamation.md),
[ADR-0003](docs/adr/0003-kyverno-admission-guardrails.md) explain authority and limits.
The [component view](docs/architecture/components.md) separates implemented and planned paths.

| Task | Scope | State |
| --- | --- | --- |
| IDP-01 | Intent/schema/CLI and real offline CI gates | Implemented locally; see validation record |
| IDP-02 | Owned local controller lifecycle and emulator qualification | Pending; requires prior PR merge |
| IDP-03 | XRDs, compositions and actual Crossplane rendering | Pending |
| IDP-04 | Complete admission/security/network policy suite | Pending |
| IDP-05 | PR environments, hibernation and TTL reclamation | Pending |
| IDP-06 | Backstage/lifecycle CLI and measured benchmark | Pending |

`make up-local` and `make down-local` deliberately return nonzero until IDP-02;
`make eval` returns nonzero until IDP-06. They perform no provisioning, deletion or
fabricated benchmark. `idp render/status/destroy` are not advertised commands yet.
Future directory READMEs reserve interfaces without controller/code stubs.

The $0-cloud goal is not proof that every emulator feature is free: current
[LocalStack licensing](https://docs.localstack.cloud/aws/licensing/) places RDS and
ElastiCache outside Hobby coverage, and Hobby requires authentication. No paid
subscription/trial or token is provisioned. IDP-02 must resolve capability/licensing
before claiming complete local emulation; offline plans or mocks cannot substitute
for actual managed-service emulation or AWS validation.

## Verification and contribution

See [actual IDP-01 validation](docs/validation-idp01.md), [AGENTS.md](AGENTS.md) and
[SECURITY.md](SECURITY.md). Main starts with only the seeded engineering contract;
implementation uses `feat/01-idp-repo-foundation` and a reviewed PR. Native Kyverno
currently tests one foundational namespace ownership/cost-center policy: valid,
missing owner, missing cost center and unrelated-namespace skip. No admission
controller is installed; these are offline decisions, not cluster enforcement.
The full TTL/pod/network/storage policy set belongs to subsequent tasks.

No production readiness, spin-up latency, savings, Day-2 RCA accuracy or integration
with the companion repository is measured here. Licensing for this new repository
has not been selected; no reuse license is implied by its public visibility.
