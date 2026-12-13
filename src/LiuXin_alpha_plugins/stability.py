"""
Read the compatibility level an SDK module promises.

Every public SDK module assigns ``__stability__`` one of the :class:`Stability`
values. ``stable`` contracts keep their documented behaviour throughout 0.2.x;
``experimental`` contracts may change within 0.2.x; ``retired`` contracts exist only
to guide migration and have no execution host. ``scripts/check_stability.py``
checks the markers against ``api/coverage.json`` without importing the SDK.

A stable package may re-export names from an experimental module only when it
lists them in its ``__experimental__`` tuple. :func:`stability_of` reports the
level of the module that defines an object, so a re-exported experimental class is
reported as experimental wherever it was imported from.
"""

import sys
from enum import StrEnum
from types import ModuleType

__stability__ = "stable"

__all__ = ["Stability", "stability_of"]


class Stability(StrEnum):
    """
    Compatibility level of an SDK module.

    Values compare equal to the strings stored in ``__stability__``.
    """

    STABLE = "stable"
    EXPERIMENTAL = "experimental"
    RETIRED = "retired"


def stability_of(target: object) -> Stability:
    """
    Return the compatibility level of an SDK module or of the module defining an object.

    Example:
        >>> from LiuXin_alpha_plugins.api.formats import HTMLStage
        >>> stability_of(HTMLStage)
        <Stability.EXPERIMENTAL: 'experimental'>
        >>> from LiuXin_alpha_plugins.api import providers
        >>> stability_of(providers)
        <Stability.STABLE: 'stable'>

    :param target: An imported module, or a class, function or other object whose
        ``__module__`` names an imported module.
    :return: The level declared by that module.
    :raises LookupError: The module is not imported or declares no level, as for
        objects defined outside the SDK.
    :raises ValueError: The module declares a value that is not a
        :class:`Stability`.
    """
    if isinstance(target, ModuleType):
        module = target
    else:
        name = getattr(target, "__module__", None)
        module = sys.modules.get(name) if isinstance(name, str) else None
        if module is None:
            raise LookupError(f"No imported module defines {target!r}")
    level = getattr(module, "__stability__", None)
    if level is None:
        raise LookupError(f"{module.__name__} declares no __stability__")
    return Stability(level)
