"""
Collect plugin declarations and publish them as unchanging snapshots.

*Sources* return declarations. *Projections* then adjust the whole list, for example to
add configured instances or mark disabled plugins. Neither may run plugin code or
refresh the registry. If a source or projection is added or removed during a refresh,
that refresh is abandoned.
"""

from __future__ import annotations

__stability__ = "stable"

from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field, replace
from threading import RLock, local
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.registry.resources import PackageResources

from LiuXin_alpha_plugins.registry.models import PluginDescription


class PluginRegistryError(ValueError):
    """
    Report a problem with finding or looking up plugins.


    :ivar code: Short stable identifier for the problem, for programs to match on.
    """

    def __init__(self, message: str, code: str = "plugin_unavailable") -> None:
        """
        Describe the problem.


        :param message: Explanation for people.
        :param code: Short stable identifier.
        :return: None.
        """
        super().__init__(message)
        self.code = code


@dataclass(frozen=True, slots=True)
class ImplementationReference:
    """
    Say where a plugin's code is and how to load it.


    :ivar location: Location as text, such as ``"package.module:Class"``.
    :ivar load: Function that imports the code and returns it. Calling it runs the
        plugin's module.
    """

    location: str
    load: Callable[[], object] = field(repr=False, compare=False)


@dataclass(frozen=True, slots=True)
class PluginRegistration:
    """
    Hold one plugin's declaration.


    :ivar description: Description for listing.
    :ivar implementation: How to load its code, or None if it has none.
    :ivar descriptor_json: Its settings file as JSON text, or None.
    :ivar descriptor_error: Why the settings file could not be read, or None.
    :ivar resources: Files of its package, or None.
    """

    description: PluginDescription
    implementation: ImplementationReference | None = None
    descriptor_json: str | None = None
    descriptor_error: str | None = None
    resources: PackageResources | None = None


@dataclass(frozen=True, slots=True)
class RegistrySnapshot:
    """
    Hold all the declarations found by one refresh. It never changes.


    :ivar generation: Number of the refresh; higher is newer.
    :ivar registrations: The declarations.
    """

    generation: int = 0
    registrations: tuple[PluginRegistration, ...] = ()

    def list(
        self,
        *,
        family: str | None = None,
        capability: str | None = None,
        scope: str | None = None,
    ) -> tuple[PluginDescription, ...]:
        """
        Return descriptions of the plugins, sorted by ID.

        Plugins that share an ID are all listed. They are marked as unavailable, and all
        but the first get an altered ID.


        :param family: Only include this kind of plugin.
        :param capability: Only include plugins that can do this.
        :param scope: Only include plugins whose settings apply to this.
        :return: The descriptions.
        :raises PluginRegistryError: If a filter is not text or is empty.
        """
        for value in (family, capability, scope):
            if value is not None and (not isinstance(value, str) or not value):
                raise PluginRegistryError(
                    "Filters must be nonempty strings.", "invalid_payload"
                )
        counts = Counter(item.description.id for item in self.registrations)
        seen: Counter[str] = Counter()
        used = set(counts)
        rows = []
        for registration in self.registrations:
            row = registration.description
            if counts[row.id] > 1:
                seen[row.id] += 1
                identity = row.id
                if seen[row.id] > 1:
                    number = seen[row.id]
                    identity = f"{row.id}:duplicate:{number}"
                    while identity in used:
                        number += 1
                        identity = f"{row.id}:duplicate:{number}"
                    used.add(identity)
                row = replace(
                    row,
                    id=identity,
                    available=False,
                    actions=(),
                    reason="Duplicate registered identity",
                )
            if (
                (family is None or row.family == family)
                and (capability is None or capability in row.capabilities)
                and (scope is None or row.scope == scope)
            ):
                rows.append(row)
        return tuple(sorted(rows, key=lambda row: row.id))

    def describe(self, identity: str) -> PluginDescription:
        """
        Return the description of one plugin.

        This also works for a shared ID, and says that it is a duplicate.


        :param identity: ID of the plugin.
        :return: The description.
        :raises PluginRegistryError: If there is no such plugin.
        """
        for row in self.list():
            if row.id == identity:
                return row
        raise PluginRegistryError("Unknown plugin identity.", "not_found")

    def registration(self, identity: str) -> PluginRegistration:
        """
        Return one plugin's full declaration.


        :param identity: ID of the plugin.
        :return: The declaration.
        :raises PluginRegistryError: If there is no such plugin or several share the ID.
        """
        matches = tuple(r for r in self.registrations if r.description.id == identity)
        if len(matches) != 1:
            raise PluginRegistryError("Plugin contribution is missing or ambiguous.")
        return matches[0]

    def resolve(self, identity: str) -> ImplementationReference:
        """
        Return the reference to one plugin's code, without loading it.

        The host should still check that the plugin is allowed to run.


        :param identity: ID of the plugin.
        :return: Reference whose ``load`` imports the code.
        :raises PluginRegistryError: If the plugin is missing, shares its ID, is
            unavailable or has no code.
        """
        item = self.registration(identity)
        if item.implementation is None or item.description.available is False:
            raise PluginRegistryError("Plugin implementation is unavailable.")
        return item.implementation


type DiscoverySource = Callable[[], Iterable[PluginRegistration]]
type Projection = Callable[[RegistrySnapshot], Iterable[PluginRegistration]]


class RegistryAttachment:
    """
    Hold a source or projection in the registry until it is closed.

    It can be used in a ``with`` block. Closing it does not affect plugins that are
    already loaded.
    """

    def __init__(self, detach: Callable[[], None]) -> None:
        """
        Remember how to remove the source.


        :param detach: Function that removes it.
        :return: None.
        """
        self._detach = detach

    def close(self) -> None:
        """
        Remove the source from the registry. Closing it twice is harmless.

        Plugins it declared stay listed until the next refresh.


        :return: None.
        """
        self._detach()

    def __enter__(self) -> RegistryAttachment:
        """
        Begin a ``with`` block that removes the source at the end.


        :return: This attachment.
        """
        return self

    def __exit__(self, *exc: object) -> None:
        """
        Remove the source at the end of a ``with`` block.


        :param exc: The usual exception type, value and traceback.
        :return: None, so an exception raised in the block continues.
        """
        self.close()


class PluginRegistry:
    """
    Collect plugin declarations from several sources.

    It can be used from several threads. Reading always uses the last successful
    refresh; nothing is listed before the first one.

    Example:
        >>> description = PluginDescription("demo:one", "one", "demo")
        >>> registry = PluginRegistry([lambda: [PluginRegistration(description)]])
        >>> registry.list()
        ()
        >>> [row.name for row in registry.refresh().list()]
        ['one']
    """

    def __init__(self, sources: Iterable[DiscoverySource] = ()) -> None:
        """
        Create a registry with some sources, without calling them.


        :param sources: Functions that return registrations.
        :return: None.
        """
        self._lock = RLock()
        self._refresh_lock = RLock()
        self._local = local()
        self._sources: dict[object, DiscoverySource] = {}
        self._projections: dict[object, Projection] = {}
        self._revision = 0
        self._snapshot = RegistrySnapshot()
        for source in sources:
            self.attach(source)

    def _attach(
        self, target: dict, callback: Callable, *, key: str | None = None
    ) -> RegistryAttachment:
        """
        Add a source or projection.


        :param target: Dictionary to add it to.
        :param callback: The function.
        :param key: Name that only one owner may hold at a time, or None.
        :return: Attachment that removes it.
        :raises TypeError: If ``callback`` cannot be called.
        :raises PluginRegistryError: If ``key`` is already taken.
        """
        if not callable(callback):
            raise TypeError("Registry source must be callable.")
        token = object() if key is None else key
        with self._lock:
            if token in target:
                raise PluginRegistryError(
                    "Registry projection already has an owner.", "registry_conflict"
                )
            target[token] = callback
            self._revision += 1
        active = True

        def detach() -> None:
            """
            Remove the function, unless that was already done.


            :return: None.
            """
            nonlocal active
            with self._lock:
                if active:
                    del target[token]
                    self._revision += 1
                    active = False

        return RegistryAttachment(detach)

    def attach(self, source: DiscoverySource) -> RegistryAttachment:
        """
        Add a source of declarations. It is first used by the next refresh.


        :param source: Function that returns registrations without running plugin code.
        :return: Attachment that removes it.
        """
        return self._attach(self._sources, source)

    def attach_projection(
        self, project: Projection, *, key: str | None = None
    ) -> RegistryAttachment:
        """
        Add a function that adjusts the list of declarations.

        Projections run in the order they were added, each on the result of the one
        before.


        :param project: Function that takes a snapshot and returns the new
            registrations.
        :param key: Name that only one projection may hold at a time, or None.
        :return: Attachment that removes it.
        :raises PluginRegistryError: If ``key`` is already taken.
        """
        return self._attach(self._projections, project, key=key)

    def snapshot(self) -> RegistrySnapshot:
        """
        Return the result of the last successful refresh.


        :return: The snapshot.
        """
        with self._lock:
            return self._snapshot

    def refresh(self) -> RegistrySnapshot:
        """
        Call every source and projection, and publish the result.

        If anything fails, the previous snapshot stays in place.


        :return: The new snapshot.
        :raises PluginRegistryError: If a source fails or returns something invalid, if
            sources were added or removed meanwhile, or if this is called from inside a
            source.
        """
        if getattr(self._local, "refreshing", False):
            raise PluginRegistryError(
                "Recursive registry refresh is unsupported.", "registry_conflict"
            )
        with self._refresh_lock:
            self._local.refreshing = True
            try:
                with self._lock:
                    revision = self._revision
                    sources = tuple(self._sources.values())
                    projections = tuple(self._projections.values())
                    generation = self._snapshot.generation + 1
                entries = tuple(item for source in sources for item in source())
                candidate = RegistrySnapshot(generation, entries)
                self._validate(candidate)
                for project in projections:
                    candidate = RegistrySnapshot(generation, tuple(project(candidate)))
                    self._validate(candidate)
                with self._lock:
                    if revision != self._revision:
                        raise PluginRegistryError(
                            "Registry sources changed during discovery.",
                            "registry_conflict",
                        )
                    self._snapshot = candidate
                return candidate
            except PluginRegistryError:
                raise
            except Exception as exc:
                raise PluginRegistryError("Plugin discovery failed.") from exc
            finally:
                self._local.refreshing = False

    @staticmethod
    def _validate(snapshot: RegistrySnapshot) -> None:
        """
        Check that a snapshot holds only well-formed declarations.


        :param snapshot: Snapshot to check.
        :return: None.
        :raises PluginRegistryError: If a declaration is malformed.
        """
        for item in snapshot.registrations:
            if not isinstance(item, PluginRegistration) or not isinstance(
                item.description, PluginDescription
            ):
                raise PluginRegistryError("Discovery returned an invalid registration.")
            row = item.description
            if any(
                not isinstance(value, str) or not value
                for value in (row.id, row.name, row.family, row.scope)
            ):
                raise PluginRegistryError("Discovery returned an invalid identity.")
            if any(
                not isinstance(values, tuple)
                for values in (row.capabilities, row.actions, row.observations)
            ):
                raise PluginRegistryError(
                    "Discovery returned mutable declaration collections."
                )
            if not all(
                isinstance(value, str) for value in (*row.capabilities, *row.actions)
            ):
                raise PluginRegistryError(
                    "Discovery returned invalid declaration collections."
                )
            if item.implementation is not None and (
                not isinstance(item.implementation, ImplementationReference)
                or not isinstance(item.implementation.location, str)
                or not callable(item.implementation.load)
            ):
                raise PluginRegistryError(
                    "Discovery returned an invalid implementation reference."
                )

    def list(self, **filters: str | None) -> tuple[PluginDescription, ...]:
        """
        Return descriptions of the plugins from the last refresh.


        :param filters: ``family``, ``capability`` or ``scope``, as for
            :meth:`RegistrySnapshot.list`.
        :return: The descriptions, sorted by ID.
        """
        return self.snapshot().list(**filters)

    def describe(self, identity: str) -> PluginDescription:
        """
        Return the description of one plugin from the last refresh.


        :param identity: ID of the plugin.
        :return: The description.
        :raises PluginRegistryError: If there is no such plugin.
        """
        return self.snapshot().describe(identity)
