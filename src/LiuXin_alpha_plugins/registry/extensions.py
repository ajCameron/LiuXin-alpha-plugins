"""
Find the extensions that installed packages offer, and match them to extension points.

An extension is declared in a JSON file inside its package. Everything here works from
those files, so no plugin code is imported.
"""

__stability__ = "stable"

import json
import re
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from importlib import metadata

from LiuXin_alpha_plugins.api.extensions import GROUP as GROUP
from LiuXin_alpha_plugins.api.extensions import ExtensionPoint as ExtensionPoint
from LiuXin_alpha_plugins.registry.models import PluginDescription, plugin_id
from LiuXin_alpha_plugins.registry.registry import (
    ImplementationReference,
    PluginRegistration,
    RegistrySnapshot,
)
from LiuXin_alpha_plugins.registry.resources import PackageResources


@dataclass(frozen=True, slots=True)
class ExtensionBinding:
    """
    Report whether an extension can be used, and what it is attached to.


    :ivar registration: The extension.
    :ivar owner_id: ID of the extension that provides the point it attaches to, or None
        if the host does.
    :ivar reason: Why it cannot be used, or None if it can.
    """

    registration: PluginRegistration
    owner_id: str | None = None
    reason: str | None = None


_NAME = re.compile(r"[a-z][a-z0-9]*(?:[.-][a-z0-9]+)*\Z")
_OBJECT = re.compile(
    r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*:[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*\Z", re.ASCII
)


def _name(value: object) -> bool:
    """
    Return whether a value is an acceptable name for an extension or point.


    :param value: Value to check.
    :return: True for lower-case words and digits joined by ``.`` or ``-``, up to 160
        characters and starting with a letter.
    """
    return isinstance(value, str) and len(value) <= 160 and bool(_NAME.fullmatch(value))


def _spec(value: object) -> dict:
    """
    Check one entry of an extension manifest.


    :param value: The entry.
    :return: The same entry.
    :raises ValueError: If a part is missing, unknown or not valid.
    """
    if not isinstance(value, dict) or set(value) - {
        "id",
        "point",
        "contract",
        "data",
        "provides",
        "implementation",
    }:
        raise ValueError("Invalid extension declaration fields")
    if not all(_name(value.get(key)) for key in ("id", "point", "contract")):
        raise ValueError("Extension id, point and contract must be namespaced tokens")
    if not isinstance(value.get("data"), dict):
        raise ValueError("Extension data must be an object")
    provides = value.get("provides", [])
    if (
        not isinstance(provides, list)
        or len(provides) > 32
        or any(
            not isinstance(point, dict)
            or set(point) != {"id", "contract"}
            or not _name(point["id"])
            or not _name(point["contract"])
            for point in provides
        )
    ):
        raise ValueError("Invalid provided extension points")
    implementation = value.get("implementation")
    if implementation is not None and (
        not isinstance(implementation, str)
        or len(implementation) > 512
        or not _OBJECT.fullmatch(implementation)
    ):
        raise ValueError("Implementation must name module:callable")
    return value


def _manifest(entry, resources: PackageResources) -> list[dict]:
    """
    Read and check a package's extension manifest.


    :param entry: Entry point whose value is the location of the JSON file.
    :param resources: Files of the package.
    :return: The entries.
    :raises ValueError: If the file is not a valid version 1 manifest.
    """
    raw = resources.read_text(entry.value, suffix=".json", max_bytes=65536)

    def invalid_constant(value):
        """
        Refuse NaN and infinity, which are not valid JSON.


        :param value: The text found.
        :return: Never returns.
        :raises ValueError: Always.
        """
        raise ValueError("Extension manifests require finite JSON numbers")

    def object_pairs(pairs):
        """
        Build a dictionary, refusing repeated names.


        :param pairs: Names and values in file order.
        :return: The dictionary.
        :raises ValueError: If a name appears twice.
        """
        value = dict(pairs)
        if len(value) != len(pairs):
            raise ValueError("Duplicate extension manifest field")
        return value

    value = json.loads(
        raw, parse_constant=invalid_constant, object_pairs_hook=object_pairs
    )
    # JSON exponent overflow also produces infinity without parse_constant.
    json.dumps(value, allow_nan=False)
    if (
        not isinstance(value, dict)
        or set(value) != {"version", "contributions"}
        or type(value["version"]) is not int
        or value["version"] != 1
        or not isinstance(value["contributions"], list)
        or len(value["contributions"]) > 128
    ):
        raise ValueError("Expected a version 1 extension manifest")
    return [_spec(item) for item in value["contributions"]]


def discover_extensions() -> tuple[PluginRegistration, ...]:
    """
    Find every extension offered by installed packages.

    A package whose manifest is not valid is listed as unavailable, with the reason. It
    does not stop the others from being found.


    :return: One registration for each package, then one for each extension.
    """
    rows = []
    distributions = {}
    for entry in metadata.entry_points(group=GROUP):
        dist = entry.dist
        name = (dist.metadata["Name"] or "unknown") if dist else "unknown"
        canonical = re.sub(r"[-_.]+", "-", name).lower()
        parent = plugin_id("distribution", name)
        version = dist.version if dist else None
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
        try:
            resources = PackageResources.from_distribution(dist)
            specs = _manifest(entry, resources)
        except (
            OSError,
            ValueError,
            TypeError,
            AttributeError,
            RecursionError,
        ) as error:
            rows.append(
                PluginRegistration(
                    PluginDescription(
                        plugin_id("extension-manifest", canonical + "/" + entry.name),
                        entry.name,
                        "extension",
                        parent_id=parent,
                        origin="installed",
                        version=version,
                        scope="deployment",
                        available=False,
                        reason="Invalid extension manifest: " + str(error)[:240],
                    )
                )
            )
            continue
        for spec in specs:
            implementation = spec.get("implementation")
            reference = None
            if implementation is not None:
                target = metadata.EntryPoint(
                    name=spec["id"], value=implementation, group=GROUP
                )
                reference = ImplementationReference(implementation, target.load)
            rows.append(
                PluginRegistration(
                    PluginDescription(
                        plugin_id("extension", canonical + "/" + spec["id"]),
                        spec["id"],
                        "extension",
                        parent_id=parent,
                        origin="installed",
                        version=version,
                        scope="deployment",
                        actions=("enable", "disable"),
                        capabilities=(
                            spec["contract"],
                            spec["point"],
                            *(point["id"] for point in spec.get("provides", [])),
                        ),
                    ),
                    reference,
                    json.dumps(spec, allow_nan=False),
                    resources=resources,
                )
            )
    return (*distributions.values(), *rows)


def bind_extensions(
    snapshot: RegistrySnapshot, points: tuple[ExtensionPoint, ...]
) -> tuple[ExtensionBinding, ...]:
    """
    Match extensions to the points they attach to.

    An extension can itself provide points for others. It is usable only if exactly one
    owner provides its point, the contracts are the same text, and that owner is usable
    too. Disabled extensions, duplicated IDs, loops and chains longer than 64 are
    reported as unusable.


    :param snapshot: Registered plugins; only extensions are looked at.
    :param points: Points that the host provides.
    :return: One result for each extension, owners before the extensions attached to
        them.
    """
    registrations = [
        row for row in snapshot.registrations if row.description.family == "extension"
    ]
    counts = Counter(row.description.id for row in registrations)
    unique = {
        row.description.id: row
        for row in registrations
        if counts[row.description.id] == 1
    }
    specs = {}
    errors = {}
    owners = defaultdict(list)
    for point in points:
        owners[point.id].append((None, point.contract))
    for row in registrations:
        identity = row.description.id
        if row.descriptor_json is None:
            errors[identity] = row.description.reason or "Missing extension declaration"
            continue
        try:
            spec = _spec(json.loads(row.descriptor_json))
        except ValueError, TypeError, RecursionError:
            errors[identity] = "Invalid extension declaration"
            continue
        specs[identity] = spec
        for point in spec.get("provides", []):
            owners[point["id"]].append((identity, point["contract"]))
    for candidates in owners.values():
        if len(candidates) > 1:
            for owner, _ in candidates:
                if owner is not None:
                    errors[owner] = "Ambiguous provided extension point"
    # Resolve iteratively so depth limits do not depend on identity/discovery
    # order, and malformed long ownership chains cannot exhaust Python's stack.
    pending = {}
    children = defaultdict(list)
    ready = deque()
    for identity, row in sorted(unique.items()):
        reason = errors.get(identity)
        owner = None
        if row.description.enabled is False:
            reason = "Extension is disabled"
        elif row.description.available is False:
            reason = row.description.reason or "Extension is unavailable"
        if reason is None:
            spec = specs[identity]
            candidates = owners.get(spec["point"], [])
            if len(candidates) != 1:
                reason = "Missing or ambiguous extension point: " + spec["point"]
            else:
                owner, contract = candidates[0]
                if spec["contract"] != contract:
                    reason = "Extension contract does not match " + spec["point"]
                elif owner is not None and owner not in unique:
                    reason = "Ambiguous extension point owner"
        pending[identity] = ExtensionBinding(row, owner, reason)
        if reason is not None or owner is None:
            ready.append(identity)
        else:
            children[owner].append(identity)
    resolved = {}
    depths = {}
    while ready:
        identity = ready.popleft()
        binding = pending[identity]
        reason = binding.reason
        depth = 1
        if reason is None and binding.owner_id is not None:
            parent = resolved[binding.owner_id]
            depth = depths[binding.owner_id] + 1
            if parent.reason:
                reason = "Extension point owner unavailable: " + binding.owner_id
            elif depth > 64:
                reason = "Extension ownership depth exceeds 64"
        resolved[identity] = ExtensionBinding(
            binding.registration, binding.owner_id, reason
        )
        depths[identity] = depth
        ready.extend(children[identity])
    for identity, binding in pending.items():
        if identity not in resolved:
            resolved[identity] = ExtensionBinding(
                binding.registration, binding.owner_id, "Extension ownership cycle"
            )
    duplicates = [
        ExtensionBinding(row, reason="Duplicate registered identity")
        for row in registrations
        if counts[row.description.id] > 1
    ]
    return (*resolved.values(), *duplicates)
