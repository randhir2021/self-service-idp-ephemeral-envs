"""Developer intent rejects coercion, unsafe YAML and weakened storage flags."""

import copy
import json
from pathlib import Path
from typing import Any

import pytest
import yaml
from jsonschema import Draft202012Validator  # type: ignore[import-untyped]
from pydantic import ValidationError

from packages.idp_core.schema import IntentError, Platform, json_schema, parse

SOURCE = Path("platform.yaml").read_bytes()


def test_defaults_and_export() -> None:
    document = yaml.safe_load(SOURCE)
    document.pop("ttl_hours")
    document["runtime"].pop("replicas")
    result = parse(yaml.safe_dump(document).encode())
    assert result.ttl_hours == 24 and result.runtime.replicas == 2
    assert result.postgres is not None and result.redis is not None and result.s3 is not None
    assert result.postgres.encrypted and result.redis.transit_encrypted and result.s3.versioned
    assert json.loads(Path("schemas/platform.schema.json").read_bytes()) == json_schema()
    assert json_schema()["$defs"]["Postgres"]["properties"]["encrypted"]["const"] is True
    with pytest.raises(ValidationError):
        result.owner = "other"


@pytest.mark.parametrize(
    "field,value",
    [
        ("owner", None),
        ("cost_center", None),
        ("service", "../escape"),
        ("ttl_hours", 0),
        ("ttl_hours", 169),
        ("ttl_hours", True),
        ("ttl_hours", "24"),
        ("unknown", "x"),
    ],
)
def test_invalid_top_level(field: Any, value: Any) -> None:
    doc = yaml.safe_load(SOURCE)
    if value is None:
        doc.pop(field)
    else:
        doc[field] = value
    with pytest.raises(IntentError):
        parse(yaml.safe_dump(doc).encode())


@pytest.mark.parametrize(
    "section,field",
    [
        ("postgres", "encrypted"),
        ("redis", "encrypted"),
        ("redis", "transit_encrypted"),
        ("s3", "encrypted"),
        ("s3", "public"),
        ("s3", "versioned"),
    ],
)
@pytest.mark.parametrize("value", [0, 1, 0.0, 1.0, "true", "false", None])
def test_boolean_security_flags_are_strict(section: Any, field: Any, value: Any) -> None:
    doc = yaml.safe_load(SOURCE)
    doc[section][field] = value
    with pytest.raises(IntentError):
        parse(yaml.safe_dump(doc).encode())


@pytest.mark.parametrize(
    "section,field,value",
    [
        ("postgres", "encrypted", False),
        ("redis", "transit_encrypted", False),
        ("s3", "public", True),
        ("s3", "versioned", False),
    ],
)
def test_weakened_storage_rejected(section: Any, field: Any, value: Any) -> None:
    doc = yaml.safe_load(SOURCE)
    doc[section][field] = value
    with pytest.raises(IntentError):
        parse(yaml.safe_dump(doc).encode())


@pytest.mark.parametrize(
    "raw",
    [
        b"owner: a\nowner: b",
        b"a: &x {b: 1}\nc: *x",
        b"a: !!python/object/apply:os.system [echo]",
        b"---\na: b\n---\nc: d",
        b"\xff",
        b"[]",
        b"a" * 65537,
        b"{1: value}",
        b"a: [",
    ],
)
def test_unsafe_documents(raw: Any) -> None:
    with pytest.raises(IntentError):
        parse(raw)


@pytest.mark.parametrize(
    "image", ["nginx:latest", "https://evil.invalid/image", "nginx@sha256:short"]
)
def test_images_must_be_immutable(image: Any) -> None:
    doc = yaml.safe_load(SOURCE)
    doc["runtime"]["image"] = image
    with pytest.raises(IntentError):
        parse(yaml.safe_dump(doc).encode())


@pytest.mark.parametrize("replicas", [0, 11, True, "2"])
def test_replica_bounds(replicas: Any) -> None:
    doc = yaml.safe_load(SOURCE)
    doc["runtime"]["replicas"] = replicas
    with pytest.raises(IntentError):
        parse(yaml.safe_dump(doc).encode())


def test_storage_is_optional_and_extra_fields_fail() -> None:
    doc = yaml.safe_load(SOURCE)
    for k in ["postgres", "redis", "s3"]:
        doc.pop(k)
    assert Platform.model_validate(doc).postgres is None
    bad = copy.deepcopy(doc)
    bad["runtime"]["command"] = "shell"
    with pytest.raises(IntentError):
        parse(yaml.safe_dump(bad).encode())


def test_independent_json_schema_matches_security_and_bounds() -> None:
    validator = Draft202012Validator(json_schema())
    doc = yaml.safe_load(SOURCE)
    assert not list(validator.iter_errors(doc))
    cases = []
    for field in ["owner", "cost_center"]:
        bad = copy.deepcopy(doc)
        bad.pop(field)
        cases.append(bad)
    for value in [0, 169, True, "24"]:
        bad = copy.deepcopy(doc)
        bad["ttl_hours"] = value
        cases.append(bad)
    for section, fields in {
        "postgres": ["encrypted"],
        "redis": ["encrypted", "transit_encrypted"],
        "s3": ["encrypted", "public", "versioned"],
    }.items():
        for field in fields:
            for value in [0, 1, 0.0, 1.0, "true", None]:
                bad = copy.deepcopy(doc)
                bad[section][field] = value
                cases.append(bad)
    bad = copy.deepcopy(doc)
    bad["runtime"]["command"] = "untrusted"
    cases.append(bad)
    for bad in cases:
        assert list(validator.iter_errors(bad))
        with pytest.raises(IntentError):
            parse(yaml.safe_dump(bad).encode())


@pytest.mark.parametrize("field", ["service", "owner", "cost_center", "runtime.image"])
@pytest.mark.parametrize("suffix", ["\n", "\r", "\r\n"])
def test_export_rejects_trailing_linebreaks(field: str, suffix: str) -> None:
    doc = yaml.safe_load(SOURCE)
    if field == "runtime.image":
        doc["runtime"]["image"] += suffix
    else:
        doc[field] += suffix
    assert not Draft202012Validator(json_schema()).is_valid(doc)
    with pytest.raises(IntentError):
        parse(yaml.safe_dump(doc).encode())
