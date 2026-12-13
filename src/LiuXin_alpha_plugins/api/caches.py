"""
Experimental storage-cache backend surface; the composed application CacheAPI stays host-owned.

Database, table, link, field and cardinality objects remain explicit parameters.
No host enum/dataclass identity is implied. Registers/loaders and child mutation
transactions remain host-owned; see docs/contracts.md before attempting an adapter.
"""

__stability__ = "experimental"

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Optional, Protocol, Self, Union


class CacheCapabilitiesView(Protocol):
    """
    Read-only freshness declarations compatible with capability records.

    A true ordinary-read flag does not imply that held children are live.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough cache-backends``
        for a standalone demonstration; see docs/contracts/caches.md.
    """

    @property
    def live_reads(self) -> bool:
        """
        Report whether ordinary reads reflect external database changes without reload.


        :return: Whether ordinary reads reflect external database changes without
            reload.
        """
        ...

    @property
    def live_child_objects(self) -> bool:
        """
        Report whether previously handed-out child objects continue to reflect current data.


        :return: Whether previously handed-out child objects continue to reflect current
            data.
        """
        ...

    @property
    def vectorized_helpers(self) -> bool:
        """
        Report availability of backend-specific vectorized helpers; this flag defines no helper API.


        :return: Availability of backend-specific vectorized helpers; this flag defines
            no helper API.
        """
        ...

    @property
    def requires_reload_for_external_changes(self) -> bool:
        """
        Report whether callers must reload or invalidate to observe external changes.


        :return: Whether callers must reload or invalidate to observe external changes.
        """
        ...


@dataclass(frozen=True, slots=True)
class CacheCapabilities:
    """
    Defaults describe snapshots. Flags are declarations, not verified guarantees.

    The record validates no combination of these flags.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough cache-backends``
        for a standalone demonstration; see docs/contracts/caches.md.


    :ivar live_reads: Whether ordinary reads reflect external database changes.
    :ivar live_child_objects: Whether previously returned children reflect current data.
    :ivar vectorized_helpers: Whether backend-specific vectorized helpers are
        advertised.
    :ivar requires_reload_for_external_changes: Whether external changes require
        explicit reload or invalidation.
    """

    live_reads: bool = False
    live_child_objects: bool = False
    vectorized_helpers: bool = False
    requires_reload_for_external_changes: bool = True


@dataclass(frozen=True, slots=True)
class CacheRegistration:
    """
    Passive counterpart of the existing registry record; registration is explicit.

    This record imports or registers nothing.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough cache-backends``
        for a standalone demonstration; see docs/contracts/caches.md.


    :ivar canonical_name: Canonical selector in the owning cache registry.
    :ivar cache_module: Module containing the implementation; construction does not
        import it.
    :ivar cache_attr: Implementation attribute within ``cache_module``.
    :ivar package_dir: Optional host package hint.
    :ivar aliases: Alternate selectors for the same implementation.
    """

    canonical_name: str
    cache_module: str
    cache_attr: str = "StorageCache"
    package_dir: str | None = None
    aliases: tuple[str, ...] = ()


class CacheFactory[DatabaseT, CacheT](Protocol):
    """
    Declare construction with a borrowed DatabaseT and a concrete CacheT.

    Use None for a detached instance only if the implementation supports it.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough cache-backends``
        for a standalone demonstration; see docs/contracts/caches.md.
    """

    def __call__(self, db: DatabaseT | None) -> CacheT:
        """
        Construct CacheT with the borrowed db, or detached when db is None.

        Construction must not close or take ownership of db. Loading/readiness is
        separate and follows the concrete backend's documented initialization policy.


        :param db: Borrowed database, or ``None`` when detached construction is
            supported.
        :return: New cache using the borrowed database, or a supported detached
            instance.
        """
        ...


class StorageCache[DatabaseT, TableT, LinkT, FieldT, TableKindT](Protocol):
    """
    Complete public backend method surface, excluding constructor/private helpers.

    Database handles are borrowed. close/detach_db never close the database.
    query_view is borrowed and must not be closed independently. read/reload
    establish readiness; clear removes cached data; assert_ready rejects an
    unattached or unloaded cache. Invalidation must preserve dependency freshness.
    Child objects may be snapshots even when ordinary reads are live; honor both
    capability flags. Specific cardinality returns share LinkT in this draft:
    specialize it with a union or expose richer child contracts in an adapter.

    DatabaseT is the application attachment; TableT must cover main/base table
    children, LinkT the supported cardinalities, FieldT field objects, and
    TableKindT the host's cardinality selector. No host classes are imported.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough cache-backends``
        for a standalone demonstration; see docs/contracts/caches.md.
    """

    @property
    def main_tables(self) -> Mapping[str, TableT]:
        """
        Return main-table children keyed by canonical table name.

        Treat the mapping as read-only. Child freshness follows live_child_objects,
        not merely the ordinary live_reads flag.


        :return: Main-table children keyed by canonical table name.
        """
        ...

    @property
    def link_tables(self) -> Mapping[tuple[str, str], LinkT]:
        """
        Return directed link children keyed by (source_table, destination_table).

        Direction and cardinality matter; reversing the key is not an equivalent lookup.


        :return: Directed link children keyed by (source_table, destination_table).
        """
        ...

    @property
    def fields(self) -> Mapping[str, FieldT]:
        """
        Return fields keyed by the backend's canonical field keys.

        Field objects are borrowed views or snapshots according to the capability flags.


        :return: Fields keyed by the backend's canonical field keys.
        """
        ...

    def query_view(self) -> Self:
        """
        Return a borrowed view for read/query access.

        It may be this instance. Do not close or detach it independently of the
        cache owner, and do not infer transaction ownership from access to the view.


        :return: A borrowed view for read/query access.
        """
        ...

    @property
    def catalog(self) -> Optional[DatabaseT]:
        """
        Return the borrowed database attachment, or None when detached.


        :return: The borrowed database attachment, or None when detached.
        """
        ...

    @catalog.setter
    def catalog(self, database: Optional[DatabaseT]) -> None:
        """
        Replace the borrowed attachment with database, or detach using None.

        Assignment alone does not promise a loaded cache. Implementations must
        prevent stale data being mistaken for a snapshot of the new database.


        :param database: Borrowed database attachment, or ``None`` to detach.
        :return: ``None``.
        """
        ...

    @property
    def cache_type(self) -> str:
        """
        Return the canonical backend kind used for diagnostics and explicit selection.


        :return: The canonical backend kind used for diagnostics and explicit selection.
        """
        ...

    @property
    def capabilities(self) -> CacheCapabilitiesView:
        """
        Return declared freshness/helper behavior; declarations are not runtime probes.


        :return: Declared freshness/helper behavior; declarations are not runtime
            probes.
        """
        ...

    @property
    def is_loaded(self) -> bool:
        """
        Report whether the backend currently has a usable loaded view of its data.


        :return: Whether the backend currently has a usable loaded view of its data.
        """
        ...

    @property
    def is_initialized(self) -> bool:
        """
        Report whether backend initialization has completed.

        This flag is not independently proof that the database attachment is open.


        :return: Whether backend initialization has completed.
        """
        ...

    def assert_ready(self) -> None:
        """
        Reject access when the backend is detached, unloaded or otherwise unusable.

        The concrete backend defines the exception type; callers must not treat
        readiness failure as an empty successful query.


        :return: ``None``.
        """
        ...

    def read(self, db: Optional[DatabaseT] = None) -> None:
        """
        Load backend data using db, or the existing attachment when db is None.

        The attachment is borrowed. On failure, preserve or invalidate readiness
        explicitly so partially loaded state cannot appear to be a complete snapshot.


        :param db: Borrowed database, or ``None`` to use the existing attachment.
        :return: ``None``.
        """
        ...

    def reload(self, db: Optional[DatabaseT] = None) -> None:
        """
        Refresh the backend from db or its existing attachment.

        Preserve dependency consistency across fields and links. Previously handed-out
        children may remain snapshots when live_child_objects is false.


        :param db: Borrowed database, or ``None`` to use the existing attachment.
        :return: ``None``.
        """
        ...

    def clear(self) -> None:
        """
        Discard cached state without closing the borrowed database.

        The concrete backend must describe the resulting readiness flags and whether
        a subsequent read is required before access.


        :return: ``None``.
        """
        ...

    def detach_db(self) -> Optional[DatabaseT]:
        """
        Detach and return the borrowed database, or None if already detached.

        Never close it. Cached children must not continue to masquerade as attached
        views; the backend defines whether they remain readable snapshots.


        :return: Previous borrowed database attachment, or ``None`` if already detached.
        """
        ...

    def close(self) -> None:
        """
        Release backend-owned resources without closing the borrowed database.

        Define repeat-call behavior and readiness after closure in the implementation;
        consumers should not reuse a closed cache without an explicit reload policy.


        :return: ``None``.
        """
        ...

    def read_tables(self, db: Optional[DatabaseT] = None) -> None:
        """
        Read table and link data from db or the existing borrowed attachment.

        The backend controls dependency ordering; field readiness must not be inferred
        from this partial load alone.


        :param db: Borrowed database, or ``None`` to use the existing attachment.
        :return: ``None``.
        """
        ...

    def initialize_tables(self, db: Optional[DatabaseT] = None) -> None:
        """
        Prepare table/link child structures using db or the current attachment.

        The backend defines whether preparation also loads rows; callers should use
        readiness checks rather than assuming initialization means fresh data.


        :param db: Borrowed database, or ``None`` to use the existing attachment.
        :return: ``None``.
        """
        ...

    def read_fields(self, db: Optional[DatabaseT] = None) -> None:
        """
        Read field data from db or the current borrowed attachment.

        Table/link dependencies must already be available or be initialized by the
        implementation. No database transaction ownership transfers.


        :param db: Borrowed database, or ``None`` to use the existing attachment.
        :return: ``None``.
        """
        ...

    def initialize_fields(self, db: Optional[DatabaseT] = None) -> None:
        """
        Prepare field objects using db or the current attachment.

        Keep field keys and table dependencies consistent with the selected backend;
        this hook does not register fields with an application service.


        :param db: Borrowed database, or ``None`` to use the existing attachment.
        :return: ``None``.
        """
        ...

    def get_cached_value(
        self, owner_id: int, field_key: str, default_value: object = None
    ) -> object:
        """
        Return the value for owner_id in field_key, using default_value when absent.

        Missing-value policy is distinct from an unknown field or an unready cache;
        those errors must not silently become a successful default result.


        :param owner_id: Row identity of the owner whose field values are requested.
        :param field_key: Canonical key of the field to read.
        :param default_value: Value to use for an absent value in a known, ready field.
        :return: The value for owner_id in field_key, using default_value when absent.
        """
        ...

    def get_cached_row_values(
        self, owner_id: int, field_keys: Sequence[str], default_value: object = None
    ) -> Sequence[object]:
        """
        Return values for owner_id in field_keys order.

        Use default_value for absent values under the same policy as get_cached_value.
        The order must match the requested keys, including repeated keys.


        :param owner_id: Row identity of the owner whose field values are requested.
        :param field_keys: Field keys in the desired result order, including
            repetitions.
        :param default_value: Value to use for an absent value in a known, ready field.
        :return: Values for owner_id in field_keys order.
        """
        ...

    def has_main_table(self, name: str) -> bool:
        """
        Return whether name identifies a known main table in the current cache.


        :param name: Canonical main-table name to test for membership.
        :return: Whether name identifies a known main table in the current cache.
        """
        ...

    def get_main_table(self, name: Union[str, TableT]) -> TableT:
        """
        Resolve a canonical name or compatible TableT to a main-table child.

        The backend validates passed objects and unknown names; no ownership transfers.


        :param name: Canonical table name or compatible table object.
        :return: Borrowed main-table child for the requested name or object.
        """
        ...

    def iter_main_tables(self) -> Iterable[TableT]:
        """
        Iterate main-table children without including directed link tables.


        :return: Iterable of main-table children without including directed link tables.
        """
        ...

    def get_table(self, name: str) -> TableT:
        """
        Resolve name across the backend's supported table kinds.

        TableT must be specialized broadly enough to represent every returned kind.


        :param name: Canonical table name or compatible table object.
        :return: Borrowed table child of a supported backend table kind.
        """
        ...

    def iter_tables(self) -> Iterable[TableT]:
        """
        Iterate supported table children; iteration order is backend-defined.


        :return: Iterable of supported table children; iteration order is
            backend-defined.
        """
        ...

    def has_link_table(
        self,
        src_table: Union[str, TableT],
        dst_table: Union[str, TableT],
        table_type: Optional[TableKindT] = None,
    ) -> bool:
        """
        Test for a directed relationship between src_table and dst_table.

        When table_type is supplied, require that cardinality. Names or compatible
        main-table objects may be passed; unsupported relationships are not inferred.


        :param src_table: Source table name or compatible main-table object.
        :param dst_table: Destination table name or compatible main-table object.
        :param table_type: Required host cardinality selector, or ``None`` for no
            restriction.
        :return: Whether a directed link matching the requested cardinality exists.
        """
        ...

    def get_link_table(
        self,
        src_table: Union[str, TableT],
        dst_table: Union[str, TableT],
        table_type: Optional[TableKindT] = None,
    ) -> LinkT:
        """
        Resolve a directed link for src_table/dst_table and optional table_type.

        Unknown or incompatible relationships must fail according to backend policy.
        The returned LinkT remains a borrowed child or snapshot.


        :param src_table: Source table name or compatible main-table object.
        :param dst_table: Destination table name or compatible main-table object.
        :param table_type: Required host cardinality selector, or ``None`` for no
            restriction.
        :return: Borrowed directed link child matching the optional cardinality.
        """
        ...

    def get_link_rows_for_source(
        self,
        source_table: Union[str, TableT],
        source_id: int,
        target_table: Union[str, TableT],
        *,
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence[object]:
        """
        Return link rows connecting source_id to target_table.

        source_table/target_table select direction. require_ordering requests stable
        relationship priority; type_filter restricts link type. Do not silently claim
        ordered results when the backend cannot provide the requested ordering.


        :param source_table: Source table of the directed relationship.
        :param source_id: Identity of the source row whose outgoing links are requested.
        :param target_table: Destination table of the directed relationship.
        :param require_ordering: Whether stable relationship priority ordering is
            required.
        :param type_filter: Relationship type restriction, or ``None`` for all types.
        :return: Link rows connecting source_id to target_table.
        """
        ...

    def get_one_one_link_table(
        self, src_table: Union[str, TableT], dst_table: Union[str, TableT]
    ) -> LinkT:
        """
        Resolve the directed one-to-one link between src_table and dst_table.

        Fail for an absent or mismatched relationship. LinkT is shared by all
        cardinalities in this draft; specialize it with suitable host child types.


        :param src_table: Source table name or compatible main-table object.
        :param dst_table: Destination table name or compatible main-table object.
        :return: Borrowed directed one-to-one relationship child.
        """
        ...

    def get_one_many_link_table(
        self, src_table: Union[str, TableT], dst_table: Union[str, TableT]
    ) -> LinkT:
        """
        Resolve the directed one-to-many link between src_table and dst_table.

        Fail for an absent or mismatched relationship. LinkT is shared by all
        cardinalities in this draft; specialize it with suitable host child types.


        :param src_table: Source table name or compatible main-table object.
        :param dst_table: Destination table name or compatible main-table object.
        :return: Borrowed directed one-to-many relationship child.
        """
        ...

    def get_many_one_link_table(
        self, src_table: Union[str, TableT], dst_table: Union[str, TableT]
    ) -> LinkT:
        """
        Resolve the directed many-to-one link between src_table and dst_table.

        Fail for an absent or mismatched relationship. LinkT is shared by all
        cardinalities in this draft; specialize it with suitable host child types.


        :param src_table: Source table name or compatible main-table object.
        :param dst_table: Destination table name or compatible main-table object.
        :return: Borrowed directed many-to-one relationship child.
        """
        ...

    def get_many_many_link_table(
        self, src_table: Union[str, TableT], dst_table: Union[str, TableT]
    ) -> LinkT:
        """
        Resolve the directed many-to-many link between src_table and dst_table.

        Fail for an absent or mismatched relationship. LinkT is shared by all
        cardinalities in this draft; specialize it with suitable host child types.


        :param src_table: Source table name or compatible main-table object.
        :param dst_table: Destination table name or compatible main-table object.
        :return: Borrowed directed many-to-many relationship child.
        """
        ...

    def iter_link_tables(self) -> Iterable[LinkT]:
        """
        Iterate directed relationship children, preserving their backend-defined types.


        :return: Iterable of directed relationship children, preserving their
            backend-defined types.
        """
        ...

    def has_field(self, name: str) -> bool:
        """
        Return whether name is a known canonical field key.


        :param name: Canonical field key to test for membership.
        :return: Whether name is a known canonical field key.
        """
        ...

    def get_field(self, name: Union[str, FieldT]) -> FieldT:
        """
        Resolve a field key or compatible FieldT object.

        The backend validates passed objects; a foreign field must not silently be
        treated as a child of this cache.


        :param name: Canonical field key or compatible field object within this cache.
        :return: Borrowed field child for the requested key or object.
        """
        ...

    def iter_fields(self) -> Iterable[FieldT]:
        """
        Iterate field children without granting database-write ownership.


        :return: Iterable of field children without granting database-write ownership.
        """
        ...

    def get_fields_for_table(self, table: Union[str, TableT]) -> Sequence[FieldT]:
        """
        Return fields associated with the named or supplied table.

        Association follows backend schema policy, not a substring match on field keys.


        :param table: Table name or compatible table object within this cache.
        :return: Fields associated with the named or supplied table.
        """
        ...

    def reload_main_table(
        self, name: Union[str, TableT], db: Optional[DatabaseT] = None
    ) -> None:
        """
        Refresh name from db or the current attachment and reconcile dependent data.

        name may be a table object. Existing snapshot children may retain old values;
        respect the declared held-child freshness policy.


        :param name: Canonical table name or compatible table object.
        :param db: Borrowed database, or ``None`` to use the existing attachment.
        :return: ``None``.
        """
        ...

    def reload_ids(
        self,
        table: Union[str, TableT],
        ids: Iterable[int],
        db: Optional[DatabaseT] = None,
    ) -> None:
        """
        Refresh selected ids for table, using db or the existing attachment.

        Handle deleted IDs as removals and maintain dependent fields/links. Reattaching
        a different db must not mix rows from separate catalogues.


        :param table: Table name or compatible table object within this cache.
        :param ids: Row identities whose cached values and dependencies are affected.
        :param db: Borrowed database, or ``None`` to use the existing attachment.
        :return: ``None``.
        """
        ...

    def reload_link_rows(
        self, link_table: str, row_ids: Iterable[int], db: DatabaseT | None = None
    ) -> None:
        """
        Refresh row_ids in the physical link_table using db or the attachment.

        These are link-row identities, not source book IDs. Reconcile both directions
        and dependent fields when a link changes or disappears.


        :param link_table: Physical link-table name whose rows are being refreshed.
        :param row_ids: Physical link-row identities, rather than source book
            identities.
        :param db: Borrowed database, or ``None`` to use the existing attachment.
        :return: ``None``.
        """
        ...

    def reload_link_table(
        self,
        src_table: Union[str, TableT],
        dst_table: Union[str, TableT],
        db: Optional[DatabaseT] = None,
        table_type: Optional[TableKindT] = None,
    ) -> None:
        """
        Refresh the directed src_table/dst_table relationship.

        db optionally replaces the read source; table_type selects cardinality.
        Refresh dependent fields consistently with backend invalidation policy.


        :param src_table: Source table name or compatible main-table object.
        :param dst_table: Destination table name or compatible main-table object.
        :param db: Borrowed database, or ``None`` to use the existing attachment.
        :param table_type: Required host cardinality selector, or ``None`` for no
            restriction.
        :return: ``None``.
        """
        ...

    def reload_field(
        self, name: Union[str, FieldT], db: Optional[DatabaseT] = None
    ) -> None:
        """
        Refresh the named or supplied field using db or the current attachment.

        The backend must account for any table/link data on which that field depends.


        :param name: Canonical field key or compatible field object within this cache.
        :param db: Borrowed database, or ``None`` to use the existing attachment.
        :return: ``None``.
        """
        ...

    def invalidate_table(self, table: Union[str, TableT]) -> None:
        """
        Mark or refresh table and its affected dependencies after a change.

        Invalidation need not eagerly reload, but subsequent reads must honor the
        backend's declared freshness policy.


        :param table: Table name or compatible table object within this cache.
        :return: ``None``.
        """
        ...

    def invalidate_link_table(
        self,
        src_table: Union[str, TableT],
        dst_table: Union[str, TableT],
        table_type: Optional[TableKindT] = None,
    ) -> None:
        """
        Invalidate a directed relationship and affected fields.

        Use table_type when a cardinality-specific relationship is required; do not
        reverse src_table and dst_table implicitly.


        :param src_table: Source table name or compatible main-table object.
        :param dst_table: Destination table name or compatible main-table object.
        :param table_type: Required host cardinality selector, or ``None`` for no
            restriction.
        :return: ``None``.
        """
        ...

    def invalidate_field(self, name: Union[str, FieldT]) -> None:
        """
        Invalidate the named or supplied field under the backend's refresh policy.


        :param name: Canonical field key or compatible field object within this cache.
        :return: ``None``.
        """
        ...

    def invalidate_ids(self, table: Union[str, TableT], ids: Iterable[int]) -> None:
        """
        Invalidate selected row ids in table and any affected dependent views.

        Deleted rows and changed links must not leave stale scalar/relation values.


        :param table: Table name or compatible table object within this cache.
        :param ids: Row identities whose cached values and dependencies are affected.
        :return: ``None``.
        """
        ...


class CacheTable[DatabaseT](Protocol):
    """
    Common child loading port. The borrowed catalog may be detached by its parent.

    DatabaseT identifies the attachment type; the cache owner controls its lifetime.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough cache-backends``
        for a standalone demonstration; see docs/contracts/caches.md.
    """

    @property
    def catalog(self) -> DatabaseT | None:
        """
        Return this child's borrowed database attachment, possibly None after detachment.


        :return: This child's borrowed database attachment, possibly None after
            detachment.
        """
        ...

    @catalog.setter
    def catalog(self, db: DatabaseT | None) -> None:
        """
        Set the borrowed child attachment to db without acquiring or closing it.

        The parent backend controls consistency and when this child must be reloaded.


        :param db: Borrowed database attachment, or ``None`` to detach.
        :return: ``None``.
        """
        ...

    def read(self, db: DatabaseT) -> None:
        """
        Load table data from borrowed db; do not close or commit the caller's database.


        :param db: Borrowed database from which to read; do not close or commit it.
        :return: ``None``.
        """
        ...

    def reload(self, db: DatabaseT) -> None:
        """
        Refresh table data from borrowed db under the parent cache's freshness policy.


        :param db: Borrowed database from which to read; do not close or commit it.
        :return: ``None``.
        """
        ...

    @property
    def column_headings(self) -> list[str]:
        """
        Return the table's column names in backend-defined order.


        :return: The table's column names in backend-defined order.
        """
        ...

    @property
    def column_types(self) -> dict[str, str]:
        """
        Return column-name to type-label metadata; labels follow the backend schema.


        :return: Column-name to type-label metadata; labels follow the backend schema.
        """
        ...


class MainTable[DatabaseT, ValueT](CacheTable[DatabaseT], Protocol):
    """
    Declare scalar main-table access with explicit database/value types.

    ValueT must be hashable when using set-returning helpers. Snapshot mappings
    are not write-through database row objects.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough cache-backends``
        for a standalone demonstration; see docs/contracts/caches.md.
    """

    @property
    def row_ids(self) -> Sequence[int]:
        """
        Return cached row identities; this need not imply a sorted or live sequence.


        :return: Cached row identities; this need not imply a sorted or live sequence.
        """
        ...

    @property
    def id_column(self) -> str:
        """
        Return the name of the primary row-identity column.


        :return: The name of the primary row-identity column.
        """
        ...

    def has_id(self, table_id: int) -> bool:
        """
        Return whether table_id is represented by this table view.


        :param table_id: Row identity within this table view.
        :return: Whether table_id is represented by this table view.
        """
        ...

    def get_row_snapshot(self, table_id: int) -> dict[str, ValueT]:
        """
        Return a detached mapping of column values for table_id.

        An unknown ID follows backend lookup policy. Mutating the returned mapping
        must not be used as a way to write through to the cache or database.


        :param table_id: Row identity within this table view.
        :return: A detached mapping of column values for table_id.
        """
        ...

    def linked_to(self) -> Iterable[str]:
        """
        Iterate names of tables related to this one.

        This is a method, unlike row_ids; names alone do not identify cardinality.


        :return: Iterable of names of tables related to this one.
        """
        ...

    def get_values_for(self, column: str) -> Sequence[ValueT]:
        """
        Return values in column under this child's snapshot/live policy.


        :param column: Column name within this cached table.
        :return: Values in column under this child's snapshot/live policy.
        """
        ...

    def get_unique_values(self, column: str) -> set[ValueT]:
        """
        Return distinct hashable values in column.

        Unhashable values require a concrete backend policy; this API returns a set.


        :param column: Column name within this cached table.
        :return: Distinct hashable values in column.
        """
        ...

    def get_ids_for_value(self, column: str, value: ValueT) -> set[int]:
        """
        Return IDs whose column value equals value under backend comparison rules.


        :param column: Column name within this cached table.
        :param value: Value to compare using the backend's equality policy.
        :return: IDs whose column value equals value under backend comparison rules.
        """
        ...

    def get_col_value_from_id(self, table_id: int) -> ValueT:
        """
        Return the backend's designated scalar-column value for table_id.

        This interface has no column argument; use get_row_snapshot for explicit columns.


        :param table_id: Row identity within this table view.
        :return: The backend's designated scalar-column value for table_id.
        """
        ...


class CacheField[DatabaseT, TableT](Protocol):
    """
    Common child refresh port; cardinality-specific getters/updates remain generic.

    DatabaseT is the borrowed attachment and TableT is the parent's table type.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough cache-backends``
        for a standalone demonstration; see docs/contracts/caches.md.
    """

    @property
    def field_key(self) -> str:
        """
        Return this field's canonical key in the parent cache.


        :return: This field's canonical key in the parent cache.
        """
        ...

    def read(self, db: DatabaseT) -> None:
        """
        Populate this field from borrowed db and its table/link dependencies.


        :param db: Borrowed database from which to read; do not close or commit it.
        :return: ``None``.
        """
        ...

    def get_main_table(self, name: str | TableT) -> TableT:
        """
        Resolve name or a compatible table object through the owning cache.


        :param name: Canonical table name or compatible table object.
        :return: Borrowed table child resolved through the owning cache.
        """
        ...

    def refresh_ids(self, ids: Iterable[int], db: DatabaseT | None = None) -> None:
        """
        Refresh values affected by ids using db or the existing attachment.

        Handle removed IDs as well as updates; the parent owns dependency coordination.


        :param ids: Row identities whose cached values and dependencies are affected.
        :param db: Borrowed database, or ``None`` to use the existing attachment.
        :return: ``None``.
        """
        ...

    def remove_ids(self, ids: Iterable[int]) -> None:
        """
        Remove cached values for ids without deleting database rows.


        :param ids: Row identities whose cached values and dependencies are affected.
        :return: ``None``.
        """
        ...


class LinkTable[TableKindT](Protocol):
    """
    Link identity port. Cardinality-specific update batches are not redefined.

    TableKindT is the host's enum or selector; no replacement enum is introduced.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough cache-backends``
        for a standalone demonstration; see docs/contracts/caches.md.
    """

    @property
    def table_type(self) -> TableKindT:
        """
        Return the host-specific relationship cardinality value.


        :return: The host-specific relationship cardinality value.
        """
        ...

    @property
    def priority(self) -> bool:
        """
        Report whether this relationship stores ordering/priority information.


        :return: Whether this relationship stores ordering/priority information.
        """
        ...

    @property
    def typed(self) -> bool:
        """
        Report whether link rows carry relationship type information.


        :return: Whether link rows carry relationship type information.
        """
        ...

    @property
    def primary_table(self) -> str:
        """
        Return the designated primary table name; preserve relationship direction.


        :return: The designated primary table name; preserve relationship direction.
        """
        ...

    @property
    def secondary_table(self) -> str:
        """
        Return the designated secondary table name.


        :return: The designated secondary table name.
        """
        ...

    @property
    def designated_secondary_col(self) -> str:
        """
        Return the secondary column used by this link's scalar-value helpers.


        :return: The secondary column used by this link's scalar-value helpers.
        """
        ...

    def get_primary_id_secondary_value_id_map(self) -> dict[int, int]:
        """
        Return the backend's primary-ID to designated-secondary value/ID projection.

        This legacy helper returns int values. Its cardinality reduction must be
        specified by the host; it is not a complete many-to-many relation listing.


        :return: The backend's primary-ID to designated-secondary value/ID projection.
        """
        ...

    def get_secondary_id_primary_id_map(self) -> dict[int, int]:
        """
        Return the backend's secondary-ID to primary-ID projection.

        For non-singular relations, require an explicit host reduction rule rather
        than assuming this mapping represents every link.


        :return: The backend's secondary-ID to primary-ID projection.
        """
        ...
