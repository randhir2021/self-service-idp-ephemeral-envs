"""Identical fail-closed native gates on Linux and Windows."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from packages.idp_core.schema import json_schema

ROOT = Path(__file__).resolve().parents[1]


def commands(gate: str) -> list[list[str]]:
    """List required checks; missing tools never become skipped successes."""
    py = sys.executable
    if gate == "lint":
        return [
            [py, "-m", "ruff", "check", "."],
            [py, "-m", "ruff", "format", "--check", "."],
            [py, "-m", "mypy"],
            [py, "-m", "yamllint", "."],
        ]
    if gate == "prepare":
        return [
            [
                "trivy",
                "config",
                "--cache-dir",
                ".cache/trivy",
                "--severity",
                "HIGH,CRITICAL",
                "--exit-code",
                "1",
                ".",
            ]
        ]
    if gate == "test":
        return [[py, "-m", "pytest", "tests/unit"]]
    if gate != "security":
        raise ValueError("Unknown gate")
    exported = json.dumps(json_schema(), indent=2, sort_keys=True) + "\n"
    if (ROOT / "schemas/platform.schema.json").read_text(encoding="utf-8") != exported:
        raise ValueError("JSON schema drift: regenerate python -m cli.main schema")
    return [
        ["gitleaks", "detect", "--no-banner", "--redact", "--source", "."],
        ["gitleaks", "detect", "--no-banner", "--redact", "--no-git", "--source", "."],
        [
            "trivy",
            "config",
            "--severity",
            "HIGH,CRITICAL",
            "--exit-code",
            "1",
            "--skip-check-update",
            "--skip-version-check",
            "--skip-dirs",
            ".venv,.tools,.cache,.git",
            ".",
        ],
        [
            "kubeconform",
            "-strict",
            "-summary",
            "-kubernetes-version",
            "1.35.0",
            "-schema-location",
            "schemas/{{.ResourceKind}}{{.KindSuffix}}.json",
            "platform/policies/kyverno/namespace-policy.yaml",
            "platform/policies/kyverno/tests/resources.yaml",
        ],
        ["kyverno", "test", "platform/policies/kyverno/tests", "--require-tests"],
    ]


def run(gate: str) -> int:
    """Run all mandatory commands and preserve the first failing exit code."""
    env = os.environ.copy()
    env["PATH"] = str(ROOT / ".tools/bin") + os.pathsep + env.get("PATH", "")
    env["TRIVY_CACHE_DIR"] = str(ROOT / ".cache/trivy")
    for command in commands(gate):
        command[0] = shutil.which(command[0], path=env["PATH"]) or command[0]
        print("+ " + " ".join(command), flush=True)
        try:
            status = subprocess.run(command, cwd=ROOT, env=env, check=False).returncode  # noqa: S603
        except FileNotFoundError:
            return 127
        if status:
            return status
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gate", choices=["lint", "security", "test", "prepare"])
    raise SystemExit(run(parser.parse_args().gate))
