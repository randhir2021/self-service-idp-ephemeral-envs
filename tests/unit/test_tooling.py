"""Fail-closed gates and checksum integrity of native distribution artifacts."""

import hashlib
import io
import json
import platform
import subprocess
import tarfile
import urllib.request
import zipfile
from pathlib import Path
from typing import Any
from unittest.mock import Mock

import pytest

from scripts import bootstrap, check


def test_gate_commands() -> None:
    assert len(check.commands("lint")) == 4
    assert check.commands("prepare")[0][0] == "trivy"
    assert len(check.commands("security")) == 5
    assert check.commands("test")[0][-1] == "tests/unit"
    with pytest.raises(ValueError):
        check.commands("apply")


@pytest.mark.parametrize("status", [0, 9])
def test_gate_stops(monkeypatch: Any, status: Any) -> None:
    runner = Mock(return_value=subprocess.CompletedProcess([], status))
    monkeypatch.setattr(subprocess, "run", runner)
    assert check.run("lint") == status
    assert runner.call_count == (1 if status else 4)


def test_missing_tool_fails(monkeypatch: Any) -> None:
    monkeypatch.setattr(subprocess, "run", Mock(side_effect=FileNotFoundError()))
    assert check.run("lint") == 127


def test_schema_drift_fails(tmp_path: Any, monkeypatch: Any) -> None:
    (tmp_path / "schemas").mkdir()
    (tmp_path / "schemas/platform.schema.json").write_text("{}")
    monkeypatch.setattr(check, "ROOT", tmp_path)
    with pytest.raises(ValueError, match="drift"):
        check.commands("security")


def archive(kind: Any) -> bytes:
    buffer = io.BytesIO()
    if kind == "zip":
        with zipfile.ZipFile(buffer, "w") as z:
            z.writestr("nested/tool.exe", b"executable")
    else:
        with tarfile.open(fileobj=buffer, mode="w:gz") as t:
            item = tarfile.TarInfo("nested/tool.exe")
            item.size = 10
            t.addfile(item, io.BytesIO(b"executable"))
    return buffer.getvalue()


@pytest.mark.parametrize("kind", ["zip", "tar.gz"])
def test_exact_member_without_path_extraction(kind: Any) -> None:
    assert bootstrap.executable(archive(kind), "tool.exe", "tool." + kind) == b"executable"


def test_install_verified_and_modified_cache(tmp_path: Any, monkeypatch: Any) -> None:
    monkeypatch.setattr(bootstrap, "ROOT", tmp_path)
    data = archive("zip")
    checksum = hashlib.sha256(data).hexdigest()
    monkeypatch.setattr(urllib.request, "urlopen", lambda *a, **kw: io.BytesIO(data))
    bootstrap.install("tool", "https://github.com/vendor/release/tool.zip", checksum, ".exe")
    assert (tmp_path / ".tools/bin/tool.exe").read_bytes() == b"executable"
    (tmp_path / ".tools/downloads" / checksum).write_bytes(b"modified")
    with pytest.raises(ValueError, match="checksum"):
        bootstrap.install("tool", "https://github.com/vendor/release/tool.zip", checksum, ".exe")
    with pytest.raises(ValueError, match="official"):
        bootstrap.install("tool", "https://evil.invalid/tool.zip", checksum, ".exe")


def test_bootstrap_supported_and_unsupported(tmp_path: Any, monkeypatch: Any) -> None:
    monkeypatch.setattr(bootstrap, "ROOT", tmp_path)
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts/tools.lock.json").write_text(
        json.dumps({"linux": {"tool": ["url", "sha"]}})
    )
    monkeypatch.setattr(platform, "system", lambda: "Linux")
    monkeypatch.setattr(platform, "machine", lambda: "x86_64")
    install = Mock()
    monkeypatch.setattr(bootstrap, "install", install)
    bootstrap.main()
    install.assert_called_once_with("tool", "url", "sha", "")
    monkeypatch.setattr(platform, "system", lambda: "unsupported")
    with pytest.raises(RuntimeError):
        bootstrap.main()


@pytest.mark.parametrize(
    "path",
    [
        "platform/policies/kyverno/namespace-policy.yaml",
        "platform/policies/kyverno/tests/resources.yaml",
    ],
)
def test_offline_schemas_reject_unknown_fields(path: str) -> None:
    import os

    import yaml

    document = next(yaml.safe_load_all(Path(path).read_text(encoding="utf-8")))
    document.setdefault("spec", {})["unknownUnreviewedProperty"] = True
    tool = Path(".tools/bin") / ("kubeconform.exe" if os.name == "nt" else "kubeconform")
    result = subprocess.run(  # noqa: S603 - Pinned offline validator; no cluster calls.
        [
            str(tool.resolve()),
            "-strict",
            "-schema-location",
            "schemas/{{.ResourceKind}}{{.KindSuffix}}.json",
            "-",
        ],
        input=yaml.safe_dump(document),
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 1
    assert "additional properties" in result.stdout
