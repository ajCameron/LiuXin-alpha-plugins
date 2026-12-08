"""Draft native/fallback module declarations; importing them never loads native code."""

from dataclasses import dataclass
from types import ModuleType
from typing import Literal, Protocol


class UtilityProbe(Protocol):
    """Optional module function, called explicitly by the host resolver.

    False or an exception means unavailable. An absent probe is permitted by the
    current resolver. A successful probe proves readiness only at probe time.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough native-utilities``
        for a standalone demonstration; see docs/drafts/utilities.md.
    """

    def __liuxin_plugin_probe__(self) -> tuple[bool, str]:
        """Return (available, reason) when the host explicitly probes this module.

        Use a diagnostic reason without secrets. False or an exception causes the
        current resolver to reject that candidate; importing this protocol runs no probe.
        """
        ...


@dataclass(frozen=True, slots=True)
class UtilityDeclaration:
    """Proposed export inventory. This does not amend the host's allowlist.

    Attributes:
        name is an existing host allowlist key; exports names required module
        attributes. layers is the proposed compiled/alpha/beta/legacy preference
        order. This description neither changes the allowlist nor checks an ABI.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough native-utilities``
        for a standalone demonstration; see docs/drafts/utilities.md.
    """

    name: str
    exports: tuple[str, ...]
    layers: tuple[Literal["compiled", "alpha", "beta", "legacy"], ...] = (
        "compiled",
        "alpha",
        "beta",
        "legacy",
    )


class UtilityResolver(Protocol):
    """Existing mapping access shape; host owns resolution, probing and cache writes.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough native-utilities``
        for a standalone demonstration; see docs/drafts/utilities.md.
    """

    def __getitem__(self, name: str) -> tuple[ModuleType | None, str | None]:
        """Resolve an allowlisted name to (module, error), possibly loading it lazily.

        A successful lookup normally returns (module, None); unavailable modules use
        (None, diagnostic). Unknown names raise KeyError. Native execution, fallback
        selection and persistent cache writes belong to the concrete host resolver.
        """
        ...
