# IDP-01 local validation — 15 December 2026

Branch feat/01-idp-repo-foundation, based on seeded engineering-contract main
c808b44a99b66ac893ec1251fb780d3325b57ce9. This record covers local verification;
GitHub PR/CI outcome is recorded separately by the publishing coordinator.

Actual commands used the isolated project Python 3.13.15 venv, pinned native tools,
GNU Make and Git Bash on Windows:

```powershell
./.venv/Scripts/python.exe -m pip install -r requirements-dev.txt
./.venv/Scripts/python.exe -m pip install --no-deps -e .
./scripts/local-windows.ps1 -Targets @('bootstrap','lint','security','test')
# After final shared-contract and independent validator regression changes:
./scripts/local-windows.ps1 -Targets @('lint','security','test')
./.venv/Scripts/idp.exe validate platform.yaml
```

- Lint: Ruff checks and format on 27 Python files, strict mypy across 11 source/test
  modules, and YAML lint passed.
- Security: native Gitleaks source/history scans, Trivy config with zero
  HIGH/CRITICAL findings, 5/5 strict offline resources (0 missing/skipped), and
  4/4 Kyverno cases passed. Cases include valid intent, two expected ownership
  denials and unrelated namespace scope skip; no admission controller installed.
- Tests: **101 passed**, with **96.51%** coverage across all implemented core,
  CLI and Python operator tooling; enforced floor is 85%. Core is 100%, CLI 96%,
  bootstrap 95%, gate runner 93%. Tests are also included in strict mypy.
- Real installed CLI returned valid=true, service=checkout, ttl_hours=24.
- JSON Schema export drift check passed; independent Draft 2020-12 validation
  rejects numeric/string security flags, bounds, extra fields and CR/LF suffixes.
- Native unknown-field probes proved both checked-in Kubernetes resource schemas
  reject unreviewed properties. No remote fallback or missing-schema exemptions.
- The up-local capability guard returned GNU Make exit 2 with the explicit
  IDP-02/no-resources-changed message. down-local/eval share declared non-actuating
  boundaries; no teardown or benchmark was invoked as a real lifecycle operation.

One early source scan traversed generated caches before the generated-artifact
Gitleaks exclusions were installed; it was stopped and the proper source/history
scans rerun. These exclusions cover only .venv/.tools/.cache/.git, not source or
fixtures. An initial sandboxed Git Bash invocation failed with a native-loader
error; it was not counted as passing. Real native gates ran with the required
host access and passed. No security gate or coverage threshold was waived.

Source review found two validator differences that were corrected with regression
coverage: Pydantic Literal booleans accepted integer substitutes despite strict
models, and JSON Schema regex dollar anchors accepted trailing linefeeds. Shared
before-validation rejects non-boolean storage flags; shared exported not-CR/LF
metadata closes the linebreak difference. Standard JSON Schema integer semantics
still accept integral numeric values such as 1.0; the strict Python/YAML parser
rejects float tokens and remains authoritative for actual workflow input.

No AWS calls/resources, paid accounts/trials, credentials, existing cluster changes,
LocalStack/Crossplane installation, cloud encryption, real runtime image execution,
or lifecycle/forecast/cost benchmark were performed. The example digest is
explicitly synthetic validation-only input. LocalStack RDS/ElastiCache licensing
and authentication are an unresolved IDP-02 qualification prerequisite, not a
passed integration. No CI result, production readiness or tenant authentication
is inferred from these local checks.

Native bootstrap downloads only named, version/checksum-pinned official release
artifacts into this project and verifies cached archives before extraction. The
project has no runtime path dependency on the companion repository. Raw gate logs
remain in ignored .cache/final-source-gates.log and .cache/validated-gates.log.
