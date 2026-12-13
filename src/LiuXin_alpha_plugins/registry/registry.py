"""
Publish immutable discovery snapshots without executing implementations.

Sources return declarations. Projections can combine configured instances and
policy with those declarations. Both run outside the publication lock and must
be passive. Registry callbacks may inspect the preceding snapshot or attach a
source, but cannot recursively refresh. A changed attachment set invalidates an
in-flight refresh instead of publishing obsolete declarations.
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
    """A bounded discovery failure with a stable administrative error code."""

    def __init__(self, message: str, code: str = "plugin_unavailable") -> None:
        super().__init__(message)
        self.code = code


@dataclass(frozen=True, slots=True)
class ImplementationReference:
    """An opaque loader retained for explicit invocation by the owning host."""

    location: str
    load: Callable[[], object] = field(repr=False, compare=False)


@dataclass(frozen=True, slots=True)
class PluginRegistration:
    """One declaration; JSON keeps optional descriptors immutable across readers."""

    description: PluginDescription
    implementation: ImplementationReference | None = None
    descriptor_json: str | None = None
    descriptor_error: str | None = None
    resources: PackageResources | None = None


@dataclass(frozen=True, slots=True)
class RegistrySnapshot:
    """Captured registrations; neither lookup nor resolution refreshes discovery."""

    generation: int = 0
    registrations: tuple[PluginRegistration, ...] = ()

    def list(
        self,
        *,
        family: str | None = None,
        capability: str | None = None,
        scope: str | None = None,
    ) -> tuple[PluginDescription, ...]:
        """Return stable diagnostic rows, preserving conflicting declarations."""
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
        """Describe even an ambiguous identity without picking an implementation."""
        for row in self.list():
            if row.id == identity:
                return row
        raise PluginRegistryError("Unknown plugin identity.", "not_found")

    def registration(self, identity: str) -> PluginRegistration:
        """Require a unique declaration for schema inspection or resolution."""
        matches = tuple(r for r in self.registrations if r.description.id == identity)
        if len(matches) != 1:
            raise PluginRegistryError("Plugin contribution is missing or ambiguous.")
        return matches[0]

    def resolve(self, identity: str) -> ImplementationReference:
        """Return a deferred implementation; the caller still owns admission."""
        item = self.registration(identity)
        if item.implementation is None or item.description.available is False:
            raise PluginRegistryError("Plugin implementation is unavailable.")
        return item.implementation


type DiscoverySource = Callable[[], Iterable[PluginRegistration]]
type Projection = Callable[[RegistrySnapshot], Iterable[PluginRegistration]]


class RegistryAttachment:
    """Idempotent declaration detachment; it never retires borrowed resources."""

    def __init__(self, detach: Callable[[], None]) -> None:
        self._detach = detach

    def close(self) -> None:
        self._detach()

    def __enter__(self) -> RegistryAttachment:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()


class PluginRegistry:
    """Own a scoped set of discovery sources and its last complete snapshot."""

    def __init__(self, sources: Iterable[DiscoverySource] = ()) -> None:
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
            nonlocal active
            with self._lock:
                if active:
                    del target[token]
                    self._revision += 1
                    active = False

        return RegistryAttachment(detach)

    def attach(self, source: DiscoverySource) -> RegistryAttachment:
        """Attach passive declarations, visible on the next successful refresh."""
        return self._attach(self._sources, source)

    def attach_projection(
        self, project: Projection, *, key: str | None = None
    ) -> RegistryAttachment:
        """Attach an ordered passive transformation, such as management policy."""
        return self._attach(self._projections, project, key=key)

    def snapshot(self) -> RegistrySnapshot:
        """Return the last publication, which can precede an attachment change."""
        with self._lock:
            return self._snapshot

    def refresh(self) -> RegistrySnapshot:
        """Publish all declarations or raise, retaining the preceding publication."""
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
        """Inspect the current publication; refresh is an explicit operation."""
        return self.snapshot().list(**filters)

    def describe(self, identity: str) -> PluginDescription:
        """Inspect one identity in the last publication without discovering again."""
        return self.snapshot().describe(identity)
