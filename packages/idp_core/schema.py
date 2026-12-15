"""The single bounded developer-intent contract; no provisioning authority."""

from __future__ import annotations

from typing import Annotated, Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator

NO_NEWLINES = {"not": {"pattern": r"[\r\n]"}}

Name = Annotated[
    str,
    Field(pattern=r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$", max_length=40, json_schema_extra=NO_NEWLINES),
]
Image = Annotated[
    str,
    Field(
        pattern=r"^[a-z0-9][a-z0-9./:_-]*@sha256:[a-f0-9]{64}$",
        max_length=256,
        json_schema_extra=NO_NEWLINES,
    ),
]


class IntentError(ValueError):
    """Rejected intent; callers must not act on this input."""


class Frozen(BaseModel):
    """Strict models reject additional fields and implicit coercion."""

    model_config = ConfigDict(strict=True, frozen=True, extra="forbid")

    @field_validator("*", mode="before")
    @classmethod
    def literal_booleans(cls, value: Any, info: Any) -> Any:
        """Reject numeric/string substitutes for immutable security flags."""
        if (
            info.field_name in {"encrypted", "transit_encrypted", "public", "versioned"}
            and type(value) is not bool
        ):
            raise ValueError("Expected a boolean security flag")
        return value


class Runtime(Frozen):
    """Digest-pinned image and bounded desired replica count."""

    image: Image
    replicas: Annotated[int, Field(ge=1, le=10)] = 2


class Postgres(Frozen):
    """PostgreSQL storage intent; encryption cannot be disabled."""

    storage_gib: Annotated[int, Field(ge=20, le=100)] = 20
    encrypted: Literal[True] = True


class Redis(Frozen):
    """Redis cache requires encryption at rest and in transit."""

    encrypted: Literal[True] = True
    transit_encrypted: Literal[True] = True


class Bucket(Frozen):
    """Private encrypted versioned object-storage intent."""

    encrypted: Literal[True] = True
    public: Literal[False] = False
    versioned: Literal[True] = True


class Platform(Frozen):
    """Developer-owned platform.yaml; contains no credentials or commands."""

    service: Name
    owner: Name
    cost_center: Annotated[
        str, Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]{0,31}$", json_schema_extra=NO_NEWLINES)
    ]
    ttl_hours: Annotated[int, Field(ge=1, le=168)] = 24
    runtime: Runtime
    postgres: Postgres | None = None
    redis: Redis | None = None
    s3: Bucket | None = None


class UniqueLoader(yaml.SafeLoader):
    """Safe YAML loader denying aliases, anchors and duplicate mapping keys."""

    def compose_node(self, parent: Any, index: Any) -> Any:
        if self.check_event(yaml.AliasEvent) or getattr(
            self.peek_event(),  # type: ignore[no-untyped-call]
            "anchor",
            None,
        ):
            raise IntentError("YAML anchors and aliases are forbidden")
        return super().compose_node(parent, index)

    def construct_mapping(self, node: Any, deep: bool = False) -> dict[Any, Any]:
        result = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str) or key in result:
                raise IntentError("Expected unique string mapping keys")
            result[key] = self.construct_object(value_node, deep=deep)
        return result


def parse(data: bytes) -> Platform:
    """Validate UTF-8 YAML up to 64KiB without disclosing rejected input."""
    if len(data) > 65536:
        raise IntentError("Intent exceeds 64KiB")
    try:
        document = yaml.load(data.decode("utf-8"), Loader=UniqueLoader)  # noqa: S506 - SafeLoader subclass rejects aliases and duplicate keys.
        return Platform.model_validate(document)
    except IntentError:
        raise
    except Exception:
        raise IntentError("Invalid platform intent") from None


def json_schema() -> dict[str, Any]:
    """Export the same Pydantic contract for editors and automation."""
    return Platform.model_json_schema()
