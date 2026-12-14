"""Passive specifications exported by Provider packages and ZIP adapters."""

from __future__ import annotations

__stability__ = "stable"

from collections.abc import Callable, Mapping
from contextlib import AbstractContextManager
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from LiuXin_alpha_plugins.api.providers.models import API_VERSION, _token
from LiuXin_alpha_plugins.api.providers.provider_api import ProviderAPI

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.preferences import CapturedPluginPreferencesAPI

type ProviderFactory = Callable[
    [str, Mapping[str, object]], AbstractContextManager[ProviderAPI]
]


@dataclass(frozen=True, slots=True)
class ProviderPlugin:
    """
    One versioned factory, exported identically by package and ZIP adapters.

    ``name`` matches the entry-point name. Construction must be passive; the
    factory's context owns opening and closing configured source instances.
    Options are adapter-defined, never copied into discovery descriptions.
    An optional ``refresh(provider_id, options, destination, check)`` builds an
    atomic local snapshot and returns its content revision. It calls ``check``
    between bounded units of work so a worker can cancel before activation.
    Preference-aware hosts use ``context_factory(id, options, preferences)`` and
    ``context_refresh(id, options, destination, check, preferences)`` when supplied.
    These receive an injected client before initialization; old factories retain
    their explicit options contract. Standalone contexts cannot persist settings.
    """

    name: str
    factory: ProviderFactory = field(repr=False)
    api_version: int = API_VERSION
    refresh: (
        Callable[[str, Mapping[str, object], Path, Callable[[], None]], str] | None
    ) = field(default=None, repr=False)

    context_factory: (
        Callable[
            [str, Mapping[str, object], CapturedPluginPreferencesAPI],
            AbstractContextManager[ProviderAPI],
        ]
        | None
    ) = field(default=None, repr=False)
    context_refresh: (
        Callable[
            [
                str,
                Mapping[str, object],
                Path,
                Callable[[], None],
                CapturedPluginPreferencesAPI,
            ],
            str,
        ]
        | None
    ) = field(default=None, repr=False)

    def __post_init__(self) -> None:
        _token(self.name, "plugin name")
        for hook in (self.context_factory, self.context_refresh):
            if hook is not None and not callable(hook):
                raise ValueError("Preference-aware provider hooks must be callable.")
        if type(self.api_version) is not int or self.api_version != API_VERSION:
            raise ValueError("Unsupported Provider plugin API version.")
        if not callable(self.factory):
            raise ValueError("Provider plugin factory must be callable.")
        if self.refresh is not None and not callable(self.refresh):
            raise ValueError("Provider refresh hook must be callable.")
