"""
Extension declarations: the entry-point group and extension point identifiers.

Discovery and binding (``discover_extensions``, ``bind_extensions`` and their
``ExtensionBinding`` results) are in ``LiuXin_alpha_plugins.registry.extensions``; ``extension_declaration`` is in
``LiuXin_alpha_plugins.preferences.extensions``.
"""

from __future__ import annotations

__stability__ = "stable"

from dataclasses import dataclass

GROUP = "liuxin.extensions"
"""Entry-point group that extension packages register under."""


@dataclass(frozen=True, slots=True)
class ExtensionPoint:
    """An exact contract identifier, including its version, at a named point."""

    id: str
    contract: str


__all__ = [
    "GROUP",
    "ExtensionPoint",
]
