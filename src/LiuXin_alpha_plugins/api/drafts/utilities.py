"""Draft native/fallback module declarations; importing them never loads native code."""

from dataclasses import dataclass
from types import ModuleType
from typing import Literal, Protocol


class UtilityProbe(Protocol):
    """Optional module function, called explicitly by the host resolver.

    False or an exception means unavailable. An absent probe is permitted by the
    current resolver. A successful probe proves readiness only at probe time.
    """

    def __liuxin_plugin_probe__(self) -> tuple[bool, str]: ...


@dataclass(frozen=True, slots=True)
class UtilityDeclaration:
    """Proposed export inventory. This does not amend the host's allowlist."""

    name: str
    exports: tuple[str, ...]
    layers: tuple[Literal["compiled", "alpha", "beta", "legacy"], ...] = (
        "compiled",
        "alpha",
        "beta",
        "legacy",
    )


class UtilityResolver(Protocol):
    """Existing mapping access shape; host owns resolution, probing and cache writes."""

    def __getitem__(self, name: str) -> tuple[ModuleType | None, str | None]: ...
