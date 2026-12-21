"""
Name the parts of an extension declaration.

An installed package can offer *extensions*, each attached to a named *extension point*.
Finding them is done by ``LiuXin_alpha_plugins.registry.extensions``.
"""

from __future__ import annotations

__stability__ = "stable"

from dataclasses import dataclass

GROUP = "liuxin.extensions"
"""Entry-point group that extension packages register under."""


@dataclass(frozen=True, slots=True)
class ExtensionPoint:
    """
    Name a place where extensions can attach, and the contract they must meet.


    :ivar id: Name of the point, such as ``liuxin.cli.commands``.
    :ivar contract: Exact contract name with its version. An extension must give the
        same text.
    """

    id: str
    contract: str


__all__ = [
    "GROUP",
    "ExtensionPoint",
]
