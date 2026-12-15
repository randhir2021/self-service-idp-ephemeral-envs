"""Checksum-verify and install only the pinned x86-64 validation executables."""

from __future__ import annotations

import hashlib
import io
import json
import platform
import tarfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def executable(data: bytes, name: str, url: str) -> bytes:
    """Read one named executable without archive path extraction."""
    if url.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            return archive.read(next(x for x in archive.namelist() if Path(x).name == name))
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        member = next(x for x in archive.getmembers() if x.isfile() and Path(x.name).name == name)
        stream = archive.extractfile(member)
        if stream is None:
            raise ValueError("Missing executable")
        return stream.read()


def install(name: str, url: str, checksum: str, suffix: str) -> None:
    """Reject altered cached/downloaded artifacts before executing anything."""
    if not url.startswith("https://github.com/"):
        raise ValueError("Expected official GitHub HTTPS release")
    cache = ROOT / ".tools/downloads" / checksum
    cache.parent.mkdir(parents=True, exist_ok=True)
    if not cache.exists():
        with urllib.request.urlopen(url, timeout=120) as response:  # noqa: S310
            cache.write_bytes(response.read(134217729))
    data = cache.read_bytes()
    if len(data) > 134217728 or hashlib.sha256(data).hexdigest() != checksum:
        raise ValueError("Tool archive checksum mismatch")
    destination = ROOT / ".tools/bin" / (name + suffix)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(executable(data, name + suffix, url))
    destination.chmod(0o755)


def main() -> None:
    """Install standalone tools for supported Linux and Windows hosts."""
    system = platform.system().lower()
    if system not in {"windows", "linux"} or platform.machine().lower() not in {"amd64", "x86_64"}:
        raise RuntimeError("Use x86-64 Linux or Windows")
    manifest = json.loads((ROOT / "scripts/tools.lock.json").read_text(encoding="utf-8"))
    for name, (url, checksum) in manifest[system].items():
        install(name, url, checksum, ".exe" if system == "windows" else "")


if __name__ == "__main__":
    main()
