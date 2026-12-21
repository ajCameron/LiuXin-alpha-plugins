"""
Define what a package exports to offer a Provider.
"""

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
    Say how to create and refresh a Provider.

    Creating this record must not open files or connections; the factories do that when
    they are called. Hosts that support plugin preferences call the ``context_...``
    functions when they are present, and the plain ones otherwise.


    :ivar name: Name of the Provider. It must match the name of the entry point.
    :ivar factory: Function that takes a Provider ID and its options, and returns a
        context manager. Entering that opens the Provider and leaving it closes it.
    :ivar api_version: Version of the Provider interface.
    :ivar refresh: Function that builds a local copy of the source's data, or None if it
        keeps none. It takes a Provider ID, options, a destination path and a function
        to call regularly, which raises to cancel the work. It returns the revision of
        the data.
    :ivar context_factory: Like ``factory``, with the plugin's preferences as a third
        argument, or None.
    :ivar context_refresh: Like ``refresh``, with the plugin's preferences as a last
        argument, or None.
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
        """
        Check the name, version and functions.


        :return: None.
        :raises ValueError: If any of them is not valid.
        """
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
