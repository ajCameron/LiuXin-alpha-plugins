"""
Describe a kind of storage that Stores can be created on.
"""

from __future__ import annotations

__stability__ = "stable"

import dataclasses
from collections.abc import Callable, Mapping
from typing import Any, Literal

from LiuXin_alpha_plugins.api.storage import configuration as manager_api
from LiuXin_alpha_plugins.api.storage import models as storage_models
from LiuXin_alpha_plugins.api.storage import stores as store_api

BackendBuilder = Callable[
    [manager_api.StoreConfiguration, "StoreConstructionContext"],
    store_api.StoreAPI,
]


@dataclasses.dataclass(slots=True, frozen=True)
class StoreConstructionContext:
    """
    Carry borrowed runtime dependencies separately from durable Store options.

    This frozen dataclass retains references without validating client interfaces, copying clients,
    resolving Stores, or acquiring ownership. Builders consume only the dependencies they need and
    validate them at their own boundaries. Freezing fields does not make a client, provider, or
    resolver immutable or safe for concurrent use. No dependency serialization is performed here.

    Example:
        >>> StoreConstructionContext().s3_client is None
        True


    :ivar backend_clients: Borrowed clients keyed by canonical backend kind; a matching entry takes precedence over legacy backend-specific fields.
    :ivar s3_client: Legacy optional S3 client shortcut; use backend_clients for new integrations.
    :ivar store_resolver: Optional callback receiving an inner Store UUID for encrypted construction; its returned Store is validated by the wrapper.
    :ivar encryption_key_provider: Optional runtime provider of active/historical encryption keys, passed unchanged to EncryptedStore.
    :ivar backing_path_resolver: Optional callback receiving the complete Asset-backed StoreConfiguration and returning an accessible local container path.
    """

    backend_clients: Mapping[str, Any] = dataclasses.field(default_factory=dict)
    s3_client: Any | None = None
    store_resolver: Callable[[storage_models.StoreUUID], store_api.StoreAPI] | None = (
        None
    )
    encryption_key_provider: Any | None = None
    backing_path_resolver: Callable[[manager_api.StoreConfiguration], str] | None = None

    def client_for(self, backend_kind: str) -> Any | None:
        """
        Return an injected client for a canonical backend kind.

        A value in ``backend_clients`` wins even when it is explicitly None. The legacy
        ``s3_client`` field remains the fallback for S3 callers created before the generic mapping
        was added. No alias resolution or client-interface validation occurs here.

        Example:
            >>> client = object()
            >>> StoreConstructionContext(backend_clients={"s3": client}).client_for("s3") is client
            True


        :param backend_kind: Exact canonical backend kind used as the mapping key.
        :return: The borrowed mapped client, the legacy S3 client, or None when no client was supplied.
        """
        if backend_kind in self.backend_clients:
            return self.backend_clients[backend_kind]
        if backend_kind == "s3":
            return self.s3_client
        return None


@dataclasses.dataclass(slots=True, frozen=True)
class StorageBackendDescriptor:
    """
    Describe construction, presentation, and advertised properties of one backend family. The frozen
    dataclass performs no normalization or interface validation; registry registration separately
    checks canonical kind spelling and alias collisions. Capability flags and characteristics
    describe the family rather than probing a configured instance. They do not impose general
    runtime capability checks on builders. Referenced values are retained, not deep-copied.

    Example:
        >>> DEFAULT_BACKEND_REGISTRY.descriptor("file").kind
        'filesystem'


    :ivar kind: Canonical registry key, required to match normalize_backend_kind(kind) when registered.
    :ivar label: Human-readable backend label for presentation.
    :ivar builder: Callback invoked with a StoreConfiguration and StoreConstructionContext; callability/result type are not checked by this dataclass.
    :ivar aliases: Additional kind lookup names normalized during registration; distinct from access-protocol labels.
    :ivar access_protocol: Preferred protocol label for configuration and presentation, not automatically a lookup alias.
    :ivar access_protocol_aliases: Additional protocol labels for consumers; registration does not add them as kind aliases.
    :ivar read_only_default: Family's default read-only designation; also consulted when permitting an Asset-backed file view.
    :ivar location_type: Declared dir/file/remote location category; Asset-backed registry construction requires file.
    :ivar supports_folders: Advertised ability to expose folder-like locations, defaulting to True.
    :ivar supports_hierarchical_list: Advertised hierarchical enumeration, defaulting to True.
    :ivar supports_random_read: Advertised random reads, defaulting to True independently of other flags.
    :ivar supports_random_write: Advertised random writes, defaulting to False.
    :ivar supports_delete: Advertised deletion support, defaulting to False.
    :ivar supports_checksums: Advertised checksum support, defaulting to False.
    :ivar supports_immutable_objects: Advertised immutable-object behavior, defaulting to False.
    :ivar user_selectable: Whether filtered descriptor enumeration includes this backend for user selection.
    :ivar presentation_order: Primary ascending enumeration key, followed by kind for ties.
    :ivar policy_section: Optional backend-specific JSON policy section used by row translation.
    :ivar characteristics: Declared publication, temporary-space, limit, and usage profile; each omitted value gets a fresh default profile.
    """

    kind: str
    label: str
    builder: BackendBuilder
    aliases: tuple[str, ...] = ()
    access_protocol: str = "file"
    access_protocol_aliases: tuple[str, ...] = ()
    read_only_default: bool = False
    location_type: Literal["dir", "file", "remote"] = "remote"
    supports_folders: bool = True
    supports_hierarchical_list: bool = True
    supports_random_read: bool = True
    supports_random_write: bool = False
    supports_delete: bool = False
    supports_checksums: bool = False
    supports_immutable_objects: bool = False
    user_selectable: bool = True
    presentation_order: int = 100
    policy_section: str | None = None
    characteristics: store_api.StorageCharacteristics = dataclasses.field(
        default_factory=store_api.StorageCharacteristics
    )
