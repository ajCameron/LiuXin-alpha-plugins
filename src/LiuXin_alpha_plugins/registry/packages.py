"""
Find Providers and extensions in the installed Python packages.
"""

__stability__ = "stable"

import json
from importlib import metadata
from pathlib import PurePosixPath
from typing import Any

from LiuXin_alpha_plugins.registry.models import PluginDescription, plugin_id
from LiuXin_alpha_plugins.registry.registry import (
    ImplementationReference,
    PluginRegistration,
    PluginRegistry,
    PluginRegistryError,
    RegistrySnapshot,
)

GROUP = "liuxin.provider_descriptors"


def discover_packages() -> tuple[PluginRegistration, ...]:
    """
    Find every Provider and extension offered by installed packages.


    :return: Registrations. A package that offers both is listed once.
    """
    from LiuXin_alpha_plugins.registry.extensions import discover_extensions

    rows = []
    distributions = {}
    for row in (*discover_providers(), *discover_extensions()):
        if row.description.kind == "distribution":
            previous = distributions.get(row.description.id)
            if previous == row:
                continue
            distributions[row.description.id] = row
        rows.append(row)
    return tuple(rows)


def discover_providers() -> tuple[PluginRegistration, ...]:
    """
    Find every Provider offered by installed packages.

    If several packages offer a Provider with the same name, all are listed, and marked
    as unavailable.


    :return: One registration for each package, then one for each Provider.
    """
    providers = tuple(metadata.entry_points(group="liuxin.providers"))
    descriptors = tuple(metadata.entry_points(group=GROUP))
    distributions: dict[str, PluginRegistration] = {}
    contributions = []
    for entry in providers:
        dist = entry.dist
        name = (dist.metadata["Name"] or "unknown") if dist else "unknown"
        version = dist.version if dist else None
        parent = plugin_id("distribution", name)
        distributions[parent] = PluginRegistration(
            PluginDescription(
                parent,
                name,
                "package",
                kind="distribution",
                origin="installed",
                version=version,
            )
        )
        matches = tuple(ep for ep in providers if ep.name == entry.name)
        descriptor_entries = tuple(ep for ep in descriptors if ep.name == entry.name)
        error = None
        spec = None
        try:
            spec = read_descriptor(entry.name, matches, descriptor_entries)
        except PluginRegistryError as exc:
            error = str(exc)
        contributions.append(
            PluginRegistration(
                PluginDescription(
                    plugin_id("provider", entry.name),
                    entry.name,
                    "provider",
                    parent_id=parent,
                    origin="installed",
                    version=version,
                    available=False if error else None,
                    scope="deployment",
                    actions=("enable", "disable")
                    if error
                    else ("enable", "disable", "configuration.get"),
                    capabilities=tuple(spec.get("capabilities", ())) if spec else (),
                    reason=error
                    or (
                        "No passive descriptor; metadata is limited"
                        if spec and spec.get("limited")
                        else None
                    ),
                ),
                ImplementationReference(entry.value, entry.load),
                json.dumps(spec) if spec is not None else None,
                error,
            )
        )
    return (*distributions.values(), *contributions)


def provider_snapshot() -> RegistrySnapshot:
    """
    Find the installed Providers and return them as a snapshot.

    This is a shortcut for a host that uses only Providers.


    :return: The snapshot.
    """
    return PluginRegistry((discover_providers,)).refresh()


def read_descriptor(name: str, providers: tuple, entries: tuple) -> dict[str, Any]:
    """
    Read the JSON file that describes a Provider's settings.

    The file is optional. Without one, a minimal description marked ``limited`` is
    returned.


    :param name: Name of the Provider.
    :param providers: Entry points that offer a Provider with this name.
    :param entries: Entry points that give the location of its description.
    :return: The description.
    :raises PluginRegistryError: If the name is offered more than once, or the file is
        not valid or not part of the same package.
    """
    if len(providers) != 1:
        raise PluginRegistryError(
            "Provider contribution is missing or ambiguous.", "plugin_unavailable"
        )
    if not entries:
        return {
            "version": 1,
            "name": name,
            "fields": {},
            "additional_options": True,
            "capabilities": [],
            "limited": True,
        }
    if len(entries) != 1:
        raise PluginRegistryError(
            "Provider descriptor is ambiguous.", "plugin_unavailable"
        )
    entry = entries[0]
    package, separator, filename = entry.value.partition(":")
    if not separator:
        raise PluginRegistryError(
            "Invalid provider descriptor location.", "plugin_unavailable"
        )
    path = PurePosixPath(package.replace(".", "/")) / filename
    dist = entry.dist
    owner = providers[0].dist
    if (
        dist is None
        or owner is None
        or dist.metadata["Name"] != owner.metadata["Name"]
        or path.is_absolute()
        or ".." in path.parts
        or path.suffix != ".json"
        or str(path) not in {str(file) for file in dist.files or ()}
    ):
        raise PluginRegistryError(
            "Invalid provider descriptor ownership.", "plugin_unavailable"
        )
    try:
        with open(str(dist.locate_file(path)), "rb") as stream:
            raw = stream.read(65537)
        if len(raw) > 65536:
            raise ValueError()
        value = json.loads(raw)
        if (
            value.get("version") != 1
            or value.get("name") != name
            or not isinstance(value.get("fields"), dict)
        ):
            raise ValueError()
        if not isinstance(value.get("capabilities", []), list) or not all(
            isinstance(item, str) for item in value.get("capabilities", [])
        ):
            raise ValueError()
        for key, field in value["fields"].items():
            if (
                not isinstance(key, str)
                or not isinstance(field, dict)
                or field.get("type")
                not in ("string", "boolean", "integer", "number", "array")
            ):
                raise ValueError()
        return value
    except OSError, ValueError, TypeError, AttributeError:
        raise PluginRegistryError(
            "Invalid provider descriptor.", "plugin_unavailable"
        ) from None
