"""Experimental native/fallback module declarations; importing them never loads native code."""

__stability__ = "experimental"

from dataclasses import dataclass
from types import ModuleType
from typing import Literal, Protocol


class UtilityProbe(Protocol):
    """
    Optional module function, called explicitly by the host resolver.

    False or an exception means unavailable. An absent probe is permitted by the
    current resolver. A successful probe proves readiness only at probe time.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough native-utilities``
        for a standalone demonstration; see docs/contracts/utilities.md.
    """

    def __liuxin_plugin_probe__(self) -> tuple[bool, str]:
        """
        Return (available, reason) when the host explicitly probes this module.

        Use a diagnostic reason without secrets. False or an exception causes the
        current resolver to reject that candidate; importing this protocol runs no probe.


        :return: (available, reason) when the host explicitly probes this module.
        """
        ...


@dataclass(frozen=True, slots=True)
class UtilityDeclaration:
    """
    Proposed export inventory. This does not amend the host's allowlist.

    This description neither changes the allowlist nor checks an ABI.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough native-utilities``
        for a standalone demonstration; see docs/contracts/utilities.md.


    :ivar name: Existing key in the host's utility allowlist.
    :ivar exports: Names of required module attributes.
    :ivar layers: Proposed resolution preference across compiled, alpha, beta and legacy
        layers.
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
    """
    Existing mapping access shape; host owns resolution, probing and cache writes.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough native-utilities``
        for a standalone demonstration; see docs/contracts/utilities.md.
    """

    def __getitem__(self, name: str) -> tuple[ModuleType | None, str | None]:
        """
        Resolve an allowlisted name to (module, error), possibly loading it lazily.

        A successful lookup normally returns (module, None); unavailable modules use
        (None, diagnostic). Unknown names raise KeyError. Native execution, fallback
        selection and persistent cache writes belong to the concrete host resolver.


        :param name: Existing allowlist key to resolve; arbitrary module names are not
            permitted.
        :return: Resolved module and error pair; failed resolution may have no module.
        """
        ...
