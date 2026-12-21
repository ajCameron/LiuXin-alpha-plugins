"""
Describe plugins for listing and management.
"""

__stability__ = "stable"

from dataclasses import dataclass
from typing import Literal
from urllib.parse import quote

from LiuXin_alpha_plugins.availability import PluginObservation


def plugin_id(family: str, name: str) -> str:
    """
    Make the ID under which a plugin is listed.

    Example:
        >>> plugin_id("provider", "open library")
        'provider:open%20library'


    :param family: Kind of plugin.
    :param name: Its exact name. Special characters are escaped, so different names
        never give the same ID.
    :return: The ID.
    """
    return family + ":" + quote(name, safe="")


@dataclass(frozen=True, slots=True)
class PluginDescription:
    """
    Describe one plugin, package or configured instance.

    ``None`` means that something is not known. That is normal, because listing plugins
    does not run them.


    :ivar id: ID from :func:`plugin_id`.
    :ivar name: Name shown to users.
    :ivar family: Kind of plugin, such as ``"provider"`` or ``"extension"``.
    :ivar kind: Whether this is an installed package, a plugin from it, or a configured
        instance of a plugin.
    :ivar parent_id: ID of the package a plugin came from, or of the plugin an instance
        belongs to.
    :ivar origin: Where it came from, such as ``"bundled"`` or ``"installed"``.
    :ivar version: Version, if known.
    :ivar installed: Whether its files are present.
    :ivar enabled: Whether the user wants it on.
    :ivar available: Whether it can be used.
    :ivar runtime_state: What it was last seen doing.
    :ivar scope: What its settings apply to, such as ``"deployment"``.
    :ivar capabilities: What it can do.
    :ivar actions: Management actions that can be used on it. Unsupported ones are left
        out.
    :ivar reason: Why it is unavailable or limited, or None.
    :ivar support_status: Whether LiuXin supports this kind of plugin directly, for
        compatibility, not at all, or no longer.
    :ivar observations: What was recorded when it was loaded, started or stopped.
    """

    id: str
    name: str
    family: str
    kind: Literal["distribution", "contribution", "instance"] = "contribution"
    parent_id: str | None = None
    origin: str = "bundled"
    version: str | None = None
    installed: bool = True
    enabled: bool | None = None
    available: bool | None = None
    runtime_state: str = "unknown"
    scope: str = "diagnostic"
    capabilities: tuple[str, ...] = ()
    actions: tuple[str, ...] = ()
    reason: str | None = None
    support_status: Literal["native", "compatibility", "unavailable", "retired"] = (
        "native"
    )
    observations: tuple[PluginObservation, ...] = ()
