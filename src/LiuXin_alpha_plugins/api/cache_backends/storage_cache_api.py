"""
Define storage-backend capabilities, lifecycle contracts and common read adapters.

Backends provide table/link/field objects and their refresh policy. Common
helpers project field values and normalize source-oriented link-row access
across getter signatures. Application search, presentation and coordinated
writes belong to the composed CacheAPI. This contract does not create
connections, allocate backend registries or own database transactions.
"""

from __future__ import annotations

from LiuXin_alpha_plugins.api.cache_backends.types import InterlinkRowT, RowT

__stability__ = "experimental"
import abc
from dataclasses import dataclass
from typing import (
    TYPE_CHECKING,
    Any,
    ClassVar,
    Generic,
    Iterable,
    Mapping,
    Optional,
    Sequence,
    Union,
)

from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.base_field_api import (
    FieldBasicInterfaceAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.base_table_api import (
    StorageCacheBaseTableAPI,
    TableTypes,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.link_table_base_api import (
    StorageCacheLinkTableBaseAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.many_many_tables_api import (
    StorageCacheManyToManyLinkTable,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.many_one_tables_api import (
    StorageCacheManyToOneLinkTable,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.one_many_tables_api import (
    StorageCacheOneToManyLinkTable,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.one_one_tables_api import (
    StorageCacheOneToOneLinkTable,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.single_table_api import (
    StorageCacheSingleTableAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.types import DatabaseT

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.cache_backends.types import (
        DatabaseT,
        MainTableID,
        MainTableName,
    )
FieldKey = str
LinkTableKey = tuple[str, str]


@dataclass(frozen=True, slots=True)
class StorageCacheCapabilities:
    """
    Declare observable freshness and optional helper support for a backend.

    This frozen slots dataclass records live ordinary reads, live held-child
    behavior, vectorized helper support and whether external changes require
    reload/invalidation. Defaults describe a snapshot backend. Values are
    declarations rather than runtime probes; no consistency checks between
    flags are performed.

    Example:
        >>> StorageCacheCapabilities().requires_reload_for_external_changes
        True
    """

    live_reads: bool = False
    live_child_objects: bool = False
    vectorized_helpers: bool = False
    requires_reload_for_external_changes: bool = True


class StorageCacheAPI(abc.ABC, Generic[DatabaseT, RowT, InterlinkRowT]):
    """
    Specify storage-cache lifecycle, directed tables, fields and dependency refresh.

    Concrete plugins implement the abstract operations and initialize their
    registries. The base retains a borrowed database reference and supplies
    readiness, field-value and source-oriented link-row adapters. Abstract
    method bodies supply no default loading, validation or mutation behavior.

    Consult capabilities before relying on live reads or retained child objects.
    Ordering, reference identity and refresh granularity depend on the plugin;
    this interface adds no shared transaction or concurrency boundary.

    Example:
        Use get_cached_row_values to project several fields through a concrete
        plugin while consulting its capabilities for external-change visibility.
    """

    plugin_name: ClassVar[str] = "storage_cache"
    plugin_capabilities: ClassVar[StorageCacheCapabilities] = StorageCacheCapabilities()
    db: Optional["DatabaseT"]

    @property
    @abc.abstractmethod
    def main_tables(
        self,
    ) -> Mapping[str, StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]]:
        """
        Loaded main-table registry owned by this backend.

        Treat the returned registry as read-only. This property does not copy or
        freeze the concrete backend mapping.

        Example:
            ``storage.main_tables["works"]`` resolves a loaded main table.


        :return: Backend-owned mapping from table names to main-table views.
        """
        ...

    @property
    @abc.abstractmethod
    def link_tables(
        self,
    ) -> Mapping[
        LinkTableKey, StorageCacheLinkTableBaseAPI[Any, DatabaseT, RowT, InterlinkRowT]
    ]:
        """
        Loaded directed-link registry owned by this backend.

        Treat the returned registry as read-only. This property does not copy or
        freeze the concrete backend mapping.

        Example:
            A directed table pair selects its loaded association view.


        :return: Backend-owned mapping of link keys to directed link-table views.
        """
        ...

    @property
    @abc.abstractmethod
    def fields(
        self,
    ) -> Mapping[FieldKey, FieldBasicInterfaceAPI[Any, DatabaseT, RowT, InterlinkRowT]]:
        """
        Loaded field registry owned by this backend.

        Treat the returned registry as read-only. This property does not copy or
        freeze the concrete backend mapping.

        Example:
            ``storage.fields["works.work_title"]`` resolves a scalar field.


        :return: Backend-owned mapping from canonical keys to field views.
        """
        ...

    @abc.abstractmethod
    def query_view(self) -> StorageCacheAPI[DatabaseT, RowT, InterlinkRowT]:
        """
        Return the read view for one composed query.

        Snapshot plugins reuse themselves. A live plugin may capture an ephemeral
        view to avoid rebuilding state for every field read. This method adds no
        transaction, and the caller must not close the returned borrowed view.

        Example:
            A query reuses this view for every predicate and sort-field read.


        :return: Borrowed snapshot backend by default; live overrides return a bounded
            capture.
        """
        ...

    @abc.abstractmethod
    def __init__(self, db: Optional["DatabaseT"]) -> None:
        """
        Retain the optional database reference for later backend initialization.

        Example:
            A concrete plugin can call this constructor before creating its own
            empty table and field mappings.


        :param db: Borrowed database/catalog reference; None permits detached construction.
        :return: None; assigns db without loading rows or allocating backend registries.
        """
        ...

    @property
    @abc.abstractmethod
    def catalog(self) -> Optional["DatabaseT"]:
        """
        Expose the database reference under the public catalog alias.

        Example:
            cache.catalog and cache.db reference the same attached object.


        :return: The current db reference, including None when detached.
        """
        ...

    @catalog.setter
    @abc.abstractmethod
    def catalog(self, database: Optional["DatabaseT"]) -> None:
        """
        Assign the public catalog alias directly to the database reference.

        Example:
            Setting cache.catalog = None changes the root reference; use the
            backend lifecycle methods when child references must also be released.


        :param database: Database reference to retain, or None to detach this root reference.
        :return: None; replaces db without validation, reload or child-reference propagation.
        """
        ...

    @property
    @abc.abstractmethod
    def cache_type(self) -> str:
        """
        Return the configured plugin name as a string.

        Example:
            A plugin declaring plugin_name="schema_backed" reports schema_backed.


        :return: str(plugin_name) without registry lookup or normalization.
        """
        ...

    @property
    @abc.abstractmethod
    def capabilities(self) -> StorageCacheCapabilities:
        """
        Expose the backend's declared capability value.

        A backend may override this property when optional dependencies affect
        available helpers; this base implementation performs no capability probe.

        Example:
            Read capabilities.live_child_objects before retaining a field across reloads.


        :return: The plugin_capabilities object unchanged.
        """
        ...

    @property
    @abc.abstractmethod
    def is_loaded(self) -> bool:
        """
        Report whether the backend has loaded storage state.

        Abstract contract; the backend supplies this operation.
        Loading and initialization are distinct contract states.

        Example:
            A backend may discover objects before marking them fully initialized.


        :return: Backend-defined load-state boolean.
        """
        ...

    @property
    @abc.abstractmethod
    def is_initialized(self) -> bool:
        """
        Report whether the backend considers itself ready for normal access.

        Abstract contract; the backend supplies this operation.
        assert_ready consults this flag without checking other state.

        Example:
            A backend should report false until its required table/field initialization finishes.


        :return: Backend-defined readiness boolean.
        """
        ...

    @abc.abstractmethod
    def assert_ready(self) -> None:
        """
        Require the backend's initialized flag before proceeding.

        Do not independently check is_loaded, database attachment or child state.

        Example:
            A detached backend whose initialized flag remains true passes this check.


        :return: None when is_initialized is truthy.
        :raises RuntimeError: is_initialized is false-valued.
        """
        ...

    @abc.abstractmethod
    def read(self, db: Optional["DatabaseT"] = None) -> None:
        """
        Initialize table and field state from the selected database.

        Abstract contract. The backend controls schema discovery, data loading and publication of state.

        Example:
            A schema backend builds tables, populates them, constructs fields and reads projections.


        :param db: Optional database override; None requests use of the backend's current attachment.
        :return: None; the backend performs the requested lifecycle phase.
        """
        ...

    @abc.abstractmethod
    def reload(self, db: Optional["DatabaseT"] = None) -> None:
        """
        Reload complete storage-cache state from the selected database.

        Abstract contract. Object reuse versus replacement and failure recovery depend on the backend.

        Example:
            Reload a snapshot backend after external writes when a full rebuild is needed.


        :param db: Optional database override; None requests use of the backend's current attachment.
        :return: None; the backend performs the requested lifecycle phase.
        """
        ...

    @abc.abstractmethod
    def clear(self) -> None:
        """
        Drop cached state according to the backend lifecycle contract.

        Abstract contract; the backend supplies this operation.
        Attachment and previously handed-out child behavior are backend-specific.

        Example:
            A snapshot backend can discard registries while retaining its database attachment.


        :return: None; the backend clears its owned cache state.
        """
        ...

    @abc.abstractmethod
    def detach_db(self) -> Optional["DatabaseT"]:
        """
        Release backend database references and return the previous attachment.

        Abstract contract; the backend supplies this operation.
        Concrete implementations determine which held child references are released.

        Example:
            Detach can break references during teardown without closing the borrowed database.


        :return: Previous database reference, or None when already detached.
        """
        ...

    @abc.abstractmethod
    def close(self) -> None:
        """
        Release owned cache state and live database references.

        Abstract contract; the backend supplies this operation.
        The backend defines child cleanup and whether later reattachment is supported.

        Example:
            Snapshot plugins can implement close by clearing registries and detaching.


        :return: None; the backend performs its cache shutdown procedure.
        """
        ...

    @abc.abstractmethod
    def read_tables(self, db: Optional["DatabaseT"] = None) -> None:
        """
        Discover and construct table objects from storage metadata.

        Abstract contract. This build phase need not populate table rows.

        Example:
            A schema backend registers main tables and directed link views before initialization.


        :param db: Optional database override; None requests use of the backend's current attachment.
        :return: None; the backend performs the requested lifecycle phase.
        """
        ...

    @abc.abstractmethod
    def initialize_tables(self, db: Optional["DatabaseT"] = None) -> None:
        """
        Populate previously constructed table cache objects.

        Abstract contract. This phase uses the backend's existing table registry.

        Example:
            Read main-table and physical link rows before initializing field projections.


        :param db: Optional database override; None requests use of the backend's current attachment.
        :return: None; the backend performs the requested lifecycle phase.
        """
        ...

    @abc.abstractmethod
    def read_fields(self, db: Optional["DatabaseT"] = None) -> None:
        """
        Construct field objects from available table and relation metadata.

        Abstract contract. This build phase need not populate field values.

        Example:
            A backend can construct a scalar title field and a books-to-tags projection.


        :param db: Optional database override; None requests use of the backend's current attachment.
        :return: None; the backend performs the requested lifecycle phase.
        """
        ...

    @abc.abstractmethod
    def initialize_fields(self, db: Optional["DatabaseT"] = None) -> None:
        """
        Populate previously constructed field objects.

        Abstract contract. Underlying table data should be ready for field projection.

        Example:
            Build field value maps from the table snapshots initialized in the preceding phase.


        :param db: Optional database override; None requests use of the backend's current attachment.
        :return: None; the backend performs the requested lifecycle phase.
        """
        ...

    @abc.abstractmethod
    def get_cached_value(
        self, owner_id: "MainTableID", field_key: FieldKey, default_value: Any = None
    ) -> Any:
        """
        Read one field through the first supported value accessor.

        Try callable get_value_from_id, get_value_from_src_id, then
        get_values_from_src_id, followed by a Mapping ids_values_map. Scalar getters
        and the mapping replace None with default_value. The plural getter returns
        its result unchanged, even None or an empty sequence. Missing field, getter
        and conversion errors propagate without trying a later accessor.

        Example:
            A missing scalar returns the supplied default, while an unlinked plural
            field can return () instead of that default.


        :param owner_id: Owner identity converted with int after field resolution.
        :param field_key: Field key passed to get_field before ID conversion.
        :param default_value: Fallback returned for None on scalar or mapping paths.
        :return: Accessor result, with the fallback applied only on scalar/mapping paths.
        :raises TypeError: The resolved field has no supported accessor or mapping.
        """
        ...

    @abc.abstractmethod
    def get_cached_row_values(
        self,
        owner_id: "MainTableID",
        field_keys: Sequence[FieldKey],
        default_value: Any = None,
    ) -> Sequence[Any]:
        """
        Project field keys in caller order through get_cached_value.

        Perform no single-row snapshot or transaction across the lookups.
        A later failure propagates after earlier fields have already been read.

        Example:
            Requesting ("title", "title") returns two values in that order.


        :param owner_id: Owner identity forwarded separately for each field lookup.
        :param field_keys: Ordered field keys; duplicate keys cause repeated lookups.
        :param default_value: Fallback forwarded to each cached-value lookup.
        :return: Tuple of projected values, empty for no keys.
        """
        ...

    @abc.abstractmethod
    def has_main_table(self, name: "MainTableName") -> bool:
        """
        Test whether the backend exposes the named main table.

        Abstract contract; freshness work, if any, belongs to the backend.

        Example:
            A schema with a registered books table can answer true for books.


        :param name: Main-table name interpreted by the backend.
        :return: Boolean table presence according to backend resolution rules.
        """
        ...

    @abc.abstractmethod
    def get_main_table(
        self,
        name: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
    ) -> StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]:
        """
        Resolve a main-table name or reference through the backend.

        Abstract contract. A supplied reference identifies the requested table;
        plugins can resolve it through their registry rather than preserving identity.

        Example:
            Resolve books before inspecting its row_ids or column headings.


        :param name: Main-table name or table API reference resolved by the backend.
        :return: Resolved main-table object.
        """
        ...

    @abc.abstractmethod
    def iter_main_tables(
        self,
    ) -> Iterable[StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]]:
        """
        Iterate main-table objects exposed by this backend.

        Abstract contract; the backend supplies this operation.
        Ordering and refresh during iteration depend on the plugin.

        Example:
            Enumerate main tables to inspect their declared columns.


        :return: Iterable of main-table cache objects.
        """
        ...

    @abc.abstractmethod
    def get_table(
        self, name: str
    ) -> StorageCacheBaseTableAPI[DatabaseT, RowT, InterlinkRowT]:
        """
        Resolve a cached main or physical link table by name.

        Abstract contract; naming collisions and selection among directed views
        are resolved by the plugin.

        Example:
            A physical association-table name can resolve a link-table view.


        :param name: Table name interpreted by the backend.
        :return: Resolved table cache object.
        """
        ...

    @abc.abstractmethod
    def iter_tables(
        self,
    ) -> Iterable[StorageCacheBaseTableAPI[DatabaseT, RowT, InterlinkRowT]]:
        """
        Iterate main and link table objects exposed by this backend.

        Abstract contract; the backend supplies this operation.
        Distinct directed link views may represent the same physical table.

        Example:
            A backend can expose forward and reverse association views separately.


        :return: Iterable of table cache objects.
        """
        ...

    @abc.abstractmethod
    def has_link_table(
        self,
        src_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        dst_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        table_type: Optional[TableTypes] = None,
    ) -> bool:
        """
        Test for a directed link route with an optional cardinality requirement.

        Abstract contract. Endpoint resolution and errors for unknown tables
        belong to the backend; presence checks need not suppress all lookup errors.

        Example:
            A books-to-tags route can be requested specifically as MANY_MANY.


        :param src_table: Source table name or table API reference.
        :param dst_table: Destination table name or table API reference.
        :param table_type: Optional required relation cardinality.
        :return: Boolean presence of a route matching the optional cardinality.
        """
        ...

    @abc.abstractmethod
    def get_link_table(
        self,
        src_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        dst_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        table_type: Optional[TableTypes] = None,
    ) -> StorageCacheLinkTableBaseAPI[Any, DatabaseT, RowT, InterlinkRowT]:
        """
        Resolve a directed link route with an optional cardinality requirement.

        Abstract contract. Endpoint resolution and errors for unknown tables
        belong to the backend; presence checks need not suppress all lookup errors.

        Example:
            A books-to-tags route can be requested specifically as MANY_MANY.


        :param src_table: Source table name or table API reference.
        :param dst_table: Destination table name or table API reference.
        :param table_type: Optional required relation cardinality.
        :return: Directed link-table cache object matching the requested cardinality.
        """
        ...

    @abc.abstractmethod
    def get_link_rows_for_source(
        self,
        source_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        source_id: "MainTableID",
        target_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        *,
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence[Any]:
        """
        Read raw association rows from a source toward a target in either stored orientation.

        Try the forward route first. Only its lookup KeyError or None result
        selects reverse lookup, whose destination side represents the caller's
        source. A successful forward lookup with no rows does not try the reverse.
        Getter failures do not trigger route reversal. Payload columns are not
        rewritten to a new orientation.

        Example:
            A cache storing only tags-to-books can serve a books-to-tags request
            by selecting raw link rows for the book ID on its destination side.


        :param source_table: Source table name or table API reference.
        :param source_id: Source row identity converted with int after route selection.
        :param target_table: Destination table name or table API reference.
        :param require_ordering: Ordering hint passed to the selected side adapter.
        :param type_filter: Optional exact link-type restriction passed through supported getter parameters.
        :return: Normalized tuple of raw link-row objects from the selected directed view.
        :raises KeyError: Reverse lookup fails after no forward route was selected.
        """
        ...

    @abc.abstractmethod
    def get_one_one_link_table(
        self,
        src_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        dst_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
    ) -> StorageCacheOneToOneLinkTable[Any, DatabaseT, RowT, InterlinkRowT]:
        """
        Resolve a directed one-to-one link-table view.

        Abstract contract; the backend resolves endpoints and rejects an
        unavailable or incompatible route.

        Example:
            Use this accessor when the caller requires one-to-one association semantics.


        :param src_table: Source table name or table API reference.
        :param dst_table: Destination table name or table API reference.
        :return: Link-table object supporting the requested cardinality API.
        """
        ...

    @abc.abstractmethod
    def get_one_many_link_table(
        self,
        src_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        dst_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
    ) -> StorageCacheOneToManyLinkTable[DatabaseT, RowT, InterlinkRowT]:
        """
        Resolve a directed one-to-many link-table view.

        Abstract contract; the backend resolves endpoints and rejects an
        unavailable or incompatible route.

        Example:
            Use this accessor when the caller requires one-to-many association semantics.


        :param src_table: Source table name or table API reference.
        :param dst_table: Destination table name or table API reference.
        :return: Link-table object supporting the requested cardinality API.
        """
        ...

    @abc.abstractmethod
    def get_many_one_link_table(
        self,
        src_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        dst_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
    ) -> StorageCacheManyToOneLinkTable[DatabaseT, RowT, InterlinkRowT]:
        """
        Resolve a directed many-to-one link-table view.

        Abstract contract; the backend resolves endpoints and rejects an
        unavailable or incompatible route.

        Example:
            Use this accessor when the caller requires many-to-one association semantics.


        :param src_table: Source table name or table API reference.
        :param dst_table: Destination table name or table API reference.
        :return: Link-table object supporting the requested cardinality API.
        """
        ...

    @abc.abstractmethod
    def get_many_many_link_table(
        self,
        src_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        dst_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
    ) -> StorageCacheManyToManyLinkTable[DatabaseT, RowT, InterlinkRowT]:
        """
        Resolve a directed many-to-many link-table view.

        Abstract contract; the backend resolves endpoints and rejects an
        unavailable or incompatible route.

        Example:
            Use this accessor when the caller requires many-to-many association semantics.


        :param src_table: Source table name or table API reference.
        :param dst_table: Destination table name or table API reference.
        :return: Link-table object supporting the requested cardinality API.
        """
        ...

    @abc.abstractmethod
    def iter_link_tables(
        self,
    ) -> Iterable[StorageCacheLinkTableBaseAPI[Any, DatabaseT, RowT, InterlinkRowT]]:
        """
        Iterate registered directed link-table views.

        Abstract contract; the backend supplies this operation.
        Physical-table deduplication and iteration order are backend-specific.

        Example:
            Both books-to-tags and tags-to-books may be present.


        :return: Iterable of link-table cache objects.
        """
        ...

    @abc.abstractmethod
    def has_field(self, name: FieldKey) -> bool:
        """
        Test whether the backend resolves a storage field name.

        Abstract contract. Alias support and validation of field references
        depend on the plugin.

        Example:
            A backend may accept both books.title and an unambiguous title alias.


        :param name: Field key/name interpreted by the backend.
        :return: Boolean field presence according to backend name-resolution rules.
        """
        ...

    @abc.abstractmethod
    def get_field(
        self,
        name: Union[
            FieldKey, FieldBasicInterfaceAPI[Any, DatabaseT, RowT, InterlinkRowT]
        ],
    ) -> FieldBasicInterfaceAPI[Any, DatabaseT, RowT, InterlinkRowT]:
        """
        Resolve a field name or reference through the backend.

        Abstract contract. Registry lookup and dependency refresh belong to the
        backend; a supplied reference need not preserve object identity.

        Example:
            Resolve books.tags.tag_name to project tag values for source books.


        :param name: Field key/name or field API reference resolved by the backend.
        :return: Scalar or relation field object for the requested key.
        """
        ...

    @abc.abstractmethod
    def iter_fields(
        self,
    ) -> Iterable[FieldBasicInterfaceAPI[Any, DatabaseT, RowT, InterlinkRowT]]:
        """
        Iterate the backend's storage field objects.

        Abstract contract; the backend supplies this operation.
        Backends choose ordering, alias deduplication and refresh behavior.

        Example:
            A concrete plugin can yield each canonical field once despite several aliases.


        :return: Iterable of scalar and relation field objects.
        """
        ...

    @abc.abstractmethod
    def get_fields_for_table(
        self,
        table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
    ) -> Sequence[FieldBasicInterfaceAPI[Any, DatabaseT, RowT, InterlinkRowT]]:
        """
        Return storage fields owned by the requested source table.

        Abstract contract. Destination-table dependencies do not by themselves
        make a relation field owned by that destination.

        Example:
            A books-to-tags projection belongs to books for this enumeration.


        :param table: Main-table name or table API reference resolved by the backend.
        :return: Sequence of scalar and relation fields whose owner is that table.
        """
        ...

    @abc.abstractmethod
    def reload_main_table(
        self,
        name: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        db: Optional["DatabaseT"] = None,
    ) -> None:
        """
        Reload a main table and coordinate affected cached dependencies.

        Abstract contract. The backend defines field repair and attachment behavior.

        Example:
            Refresh books after external row edits.


        :param name: Main-table name or table API reference resolved by the backend.
        :param db: Optional database override; None requests use of the backend's current attachment.
        :return: None; the backend applies its refresh/invalidation policy.
        """
        ...

    @abc.abstractmethod
    def reload_ids(
        self,
        table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        ids: Iterable[int],
        db: Optional["DatabaseT"] = None,
    ) -> None:
        """
        Reload the entire main table for an ignored bounded-ID hint.

        This conservative default keeps plugins without bounded repair correct.
        It forwards even an empty hint as a full table reload; capable backends
        should override it to repair selected rows and dependent projections.

        Example:
            An empty ID iterator still triggers reload_main_table in this default implementation.


        :param table: Main-table name or table API reference resolved by the backend.
        :param ids: Row ID iterable ignored without consumption or conversion.
        :param db: Optional database override; None requests use of the backend's current attachment.
        :return: None; delegates to reload_main_table with the database override.
        """
        ...

    @abc.abstractmethod
    def reload_link_rows(
        self, link_table: str, row_ids: Iterable[int], db: DatabaseT | None = None
    ) -> None:
        """
        Refresh changed rows of one physical link table in every directed view.

        The default reloads each view of that table in full; backends that can
        re-read link rows by ID override it.

        Example:
            After the change log names ``tag_work_links`` row 41, refresh both the
            works-to-tags and tags-to-works views.


        :param link_table: Physical link-table name.
        :param row_ids: Changed link-row IDs, ignored by this default.
        :param db: Optional database override; None uses the current attachment.
        :return: None; every view of the table and its fields are refreshed.
        """
        ...

    @abc.abstractmethod
    def reload_link_table(
        self,
        src_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        dst_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        db: Optional["DatabaseT"] = None,
        table_type: Optional[TableTypes] = None,
    ) -> None:
        """
        Reload a directed link-table view and its affected projections.

        Abstract contract. Reverse-view and endpoint refresh depend on the implementation.

        Example:
            Refresh books-to-tags after an external association insert.


        :param src_table: Source table name or table API reference.
        :param dst_table: Destination table name or table API reference.
        :param db: Optional database override; None requests use of the backend's current attachment.
        :param table_type: Optional required relation cardinality.
        :return: None; the backend applies its refresh/invalidation policy.
        """
        ...

    @abc.abstractmethod
    def reload_field(
        self,
        name: Union[
            FieldKey, FieldBasicInterfaceAPI[Any, DatabaseT, RowT, InterlinkRowT]
        ],
        db: Optional["DatabaseT"] = None,
    ) -> None:
        """
        Rebuild one resolved storage field.

        Abstract contract. Underlying table/link freshness and alias acceptance depend on the backend.

        Example:
            Refresh a canonical books.title projection after its table cache was updated.


        :param name: Field key/name or field API reference resolved by the backend.
        :param db: Optional database override; None requests use of the backend's current attachment.
        :return: None; the backend applies its refresh/invalidation policy.
        """
        ...

    @abc.abstractmethod
    def invalidate_table(
        self,
        table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
    ) -> None:
        """
        Invalidate one complete main-table dependency.

        Abstract contract. Eager versus deferred refresh is backend-specific.

        Example:
            Mark books stale after a database change.


        :param table: Main-table name or table API reference resolved by the backend.
        :return: None; the backend applies its refresh/invalidation policy.
        """
        ...

    @abc.abstractmethod
    def invalidate_link_table(
        self,
        src_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        dst_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        table_type: Optional[TableTypes] = None,
    ) -> None:
        """
        Invalidate a directed association dependency.

        Abstract contract. The optional type constrains the requested route; refresh timing is backend-specific.

        Example:
            Mark the books-to-tags association stale after links change.


        :param src_table: Source table name or table API reference.
        :param dst_table: Destination table name or table API reference.
        :param table_type: Optional required relation cardinality.
        :return: None; the backend applies its refresh/invalidation policy.
        """
        ...

    @abc.abstractmethod
    def invalidate_field(
        self,
        name: Union[
            FieldKey, FieldBasicInterfaceAPI[Any, DatabaseT, RowT, InterlinkRowT]
        ],
    ) -> None:
        """
        Invalidate one storage field dependency.

        Abstract contract. The backend resolves the field and chooses refresh timing.

        Example:
            Mark books.title stale before its next coordinated read.


        :param name: Field key/name or field API reference resolved by the backend.
        :return: None; the backend applies its refresh/invalidation policy.
        """
        ...

    @abc.abstractmethod
    def invalidate_ids(
        self,
        table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        ids: Iterable[int],
    ) -> None:
        """
        Invalidate selected main-table row identities.

        Abstract contract. Backends may perform bounded repair, invalidate the entire table or observe live data.

        Example:
            Mark book ID 7 changed after an external edit; consult backend capabilities for visibility.


        :param table: Main-table name or table API reference resolved by the backend.
        :param ids: Durable row IDs identifying potentially changed or removed rows.
        :return: None; the backend applies its refresh/invalidation policy.
        """
        ...
