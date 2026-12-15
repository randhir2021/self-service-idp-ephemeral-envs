# AGENTS.md — Self-Service IDP Engineering & Security Contract

## 1. Architectural Mandate

You are acting as a Principal Platform Architect building `self-service-idp-ephemeral-envs`, an open-source reference Internal Developer Platform demonstrating golden-path infrastructure composition, policy-as-code guardrails, and FinOps-aware ephemeral PR environments.

Core design principles:

- **Developer Experience First:** Developers declare intent in a concise `platform.yaml` file without writing Terraform or raw Kubernetes boilerplate.
- **Zero-Trust Guardrails:** Every provisioned resource enforces encryption at rest, least-privilege IAM, non-root containers, and mandatory ownership/TTL metadata via Kyverno and schema validation.
- **100% Local Reproducibility:** Every workflow runs locally on KinD + LocalStack + Crossplane via `Makefile` targets at $0 cloud cost.

## 2. Repository Structure (Enforce Strictly)

- `cli/` — Python 3.12+ self-service CLI & schema validator (`idp validate`, `idp render`, `idp status`, `idp destroy`).
- `packages/idp_core/` — Shared Pydantic v2 models for `platform.yaml`, Kubernetes/GitHub API clients, and structured logging (`structlog`).
- `platform/crossplane/xrds/` — CompositeResourceDefinitions (`XAppEnvironment`, `XPostgresDatabase`, `XRedisCache`).
- `platform/crossplane/compositions/` — AWS/LocalStack compositions mapping claims to encrypted RDS, S3, ElastiCache, and IRSA roles.
- `platform/policies/kyverno/` — ClusterPolicies and `kyverno test` suites enforcing tags, security contexts, resource limits, and namespace isolation.
- `platform/gitops/` — ArgoCD ApplicationSets (Pull Request Generator) and environment overlays.
- `controllers/ttl_reaper/` — Automated hibernation and TTL reclamation controller/CronJob for idle and expired preview environments.
- `portal/backstage/` — `catalog-info.yaml` and Backstage Software Template definitions.
- `tests/unit/`, `tests/integration/` — Pytest suites and end-to-end lifecycle tests.
- `docs/adr/`, `docs/architecture/` — Numbered Architecture Decision Records and Mermaid C4 diagrams.

## 3. Code Quality & DRY Standards

- Enforce `ruff check`, `ruff format --check`, and `mypy --strict` across all Python modules.
- Keep `platform.yaml` parsing and Crossplane rendering logic strictly inside `packages/idp_core/`—never duplicate validation rules across the CLI and TTL reaper.
- Zero `TODO` stubs, dead code, or hardcoded credentials. Include clear docstrings on all public functions and classes.

## 4. Security & Verification Gates (Mandatory Before PR)

Before opening or updating any Pull Request, execute and pass:

1. `make lint` (`ruff`, `mypy --strict`, `yamllint`)
2. `make security` (`gitleaks detect`, `trivy config .`, `kubeconform -strict`, `kyverno test`)
3. `make test` (`pytest tests/unit` with >= 85% coverage on new code)
4. Update `README.md`, ADRs, and Mermaid diagrams whenever interfaces or architecture change.

### PR Format

- Branch: `feat/<task-id>-<short-slug>` (never commit implementation work directly to `main`).
- Title: `[<TASK-ID>] <Concise imperative summary>`
- Body: (1) Architectural Summary, (2) Security & Policy Verification results, (3) Local Validation results, (4) Risks and Rollback.

## 5. Sequential Delivery

Implement one roadmap task per PR. Use one fresh implementation task for each PR and merge its reviewed PR before beginning the next task. Do not execute future roadmap prompts as part of the current task. The initial engineering-contract seed is the explicit bootstrap exception to the implementation branch rule.

Use only synthetic local data. Never commit credentials, local state or kubeconfigs. Report actual local/emulator/cloud verification separately; do not represent unsupported emulation or offline rendering as provisioned cloud infrastructure.
