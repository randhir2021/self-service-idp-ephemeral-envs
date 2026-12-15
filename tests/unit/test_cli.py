"""CLI contracts expose only read-only supported operations and redact invalid payloads."""

import json
import sys
from typing import Any

import pytest

from cli.main import main


@pytest.mark.parametrize("args", [["validate", "platform.yaml"], ["schema"]])
def test_success(args: Any, monkeypatch: Any, capsys: Any) -> None:
    monkeypatch.setattr(sys, "argv", ["idp", *args])
    main()
    output = json.loads(capsys.readouterr().out)
    assert output.get("valid", True)


@pytest.mark.parametrize("data", [b"owner: PRIVATE-SENTINEL", b"a" * 65537])
def test_redacted_errors(data: Any, tmp_path: Any, monkeypatch: Any, capsys: Any) -> None:
    path = tmp_path / "input.yaml"
    path.write_bytes(data)
    monkeypatch.setattr(sys, "argv", ["idp", "validate", str(path)])
    with pytest.raises(SystemExit) as error:
        main()
    assert error.value.code == 1
    assert "PRIVATE-SENTINEL" not in capsys.readouterr().err


def test_missing_file(monkeypatch: Any) -> None:
    monkeypatch.setattr(sys, "argv", ["idp", "validate", "does-not-exist.yaml"])
    with pytest.raises(SystemExit):
        main()
