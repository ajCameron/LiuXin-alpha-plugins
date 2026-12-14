"""
Represent advisory placement hints and project structural WEMI metadata.

Hint values carry caller-supplied or derived suggestions without allocating storage.
Projection lives at this boundary rather than on catalogue metadata objects, keeping
metadata independent from storage concerns. Private relation/projector helpers are
co-located because they implement the public ``derive_storage_hints`` conversion;
they are not exported API. Projection does not validate destinations or snapshot
relations.
"""

from __future__ import annotations

__stability__ = "stable"

import dataclasses
from collections.abc import Iterable, Mapping
from typing import Protocol, TypeAlias, runtime_checkable

StorageHintScalar: TypeAlias = str | int | float | bool | None
StorageHintValue: TypeAlias = (
    StorageHintScalar
    | list["StorageHintValue"]
    | tuple["StorageHintValue", ...]
    | Mapping[str, "StorageHintValue"]
)
StorageHintRecord: TypeAlias = Mapping[str, StorageHintValue]
MutableStorageHintRecord: TypeAlias = dict[str, StorageHintValue]


@dataclasses.dataclass(frozen=True, slots=True)
class WorkStorageHints:
    """
    Carry Work-level titles, agents, facets, and suggested placement components. The Work projector
    includes all distinct agent displays in primary_agents and normalizes format candidates to
    uppercase.

    Construction performs no field validation, normalization, or recursive freezing. Frozen
    attributes prevent reassignment; nested values such as extra remain mutable, and annotations do
    not coerce supplied containers.

    Example:
        >>> WorkStorageHints(title="Permutation City").title
        'Permutation City'


    :ivar work_id: Optional catalogue Work identifier; no existence or positivity check is made.
    :ivar title: Optional display title selected for placement or filename suggestions.
    :ivar canonical_title: Optional preferred Work title, distinct from an Expression title override.
    :ivar sort_title: Optional Work sorting title; no sort-key normalization is applied here.
    :ivar work_type: Optional Work classification such as novel; vocabulary is not checked.
    :ivar medium: Optional Work medium such as text; vocabulary is not checked.
    :ivar primary_agents: Ordered agent display strings; projection-specific selection determines which agents appear.
    :ivar series: Ordered series display strings usable as a folder fallback.
    :ivar genres: Ordered genre display strings, without vocabulary validation.
    :ivar subjects: Ordered subject display strings, without vocabulary validation.
    :ivar languages: Ordered language displays, which need not be standardized language codes.
    :ivar labels: Ordered operational label displays.
    :ivar manifestation_types: Ordered carrier/type/binding suggestions from linked Manifestations.
    :ivar file_formats: Ordered format suggestions whose normalization depends on the producing projection.
    :ivar preferred_folder_tokens: Suggested path components in placement order; no filesystem sanitization is applied.
    :ivar preferred_filename_stem: Optional suggested basename without an added extension; no filename policy is enforced.
    :ivar extra: Additional producer-specific hints; the default is a fresh mutable dictionary.
    """

    work_id: int | None = None
    title: str | None = None
    canonical_title: str | None = None
    sort_title: str | None = None
    work_type: str | None = None
    medium: str | None = None
    primary_agents: tuple[str, ...] = ()
    series: tuple[str, ...] = ()
    genres: tuple[str, ...] = ()
    subjects: tuple[str, ...] = ()
    languages: tuple[str, ...] = ()
    labels: tuple[str, ...] = ()
    manifestation_types: tuple[str, ...] = ()
    file_formats: tuple[str, ...] = ()
    preferred_folder_tokens: tuple[str, ...] = ()
    preferred_filename_stem: str | None = None
    extra: StorageHintRecord = dataclasses.field(default_factory=dict)

    def to_mapping(self) -> MutableStorageHintRecord:
        """
        Convert every dataclass field to a new dictionary using dataclasses.asdict. Nested
        dataclasses and containers are recursively converted and other values are deep-copied; this
        is neither a shallow view nor a JSON serialization guarantee. Conversion/copy failures
        propagate.

        Example:
            >>> hints = WorkStorageHints(extra={"source": "catalogue"})
            >>> mapping = hints.to_mapping()
            >>> mapping["extra"] is hints.extra
            False
            >>> mapping["extra"]["source"]
            'catalogue'


        :return: New dictionary of all fields, retaining tuple/list container forms according to dataclasses.asdict.
        """
        return dataclasses.asdict(self)


@dataclasses.dataclass(frozen=True, slots=True)
class ExpressionStorageHints:
    """
    Carry Expression identity, title override, language, agents, and facets. Structural projection
    uses the first language display for language_code and retains primary agent links or a sole
    agent link.

    Construction performs no field validation, normalization, or recursive freezing. Frozen
    attributes prevent reassignment; nested values such as extra remain mutable, and annotations do
    not coerce supplied containers.

    Example:
        >>> ExpressionStorageHints(language_code="en").language_code
        'en'


    :ivar expression_id: Optional catalogue Expression identifier, without a referential-integrity check.
    :ivar work_id: Optional catalogue Work identifier; no existence or positivity check is made.
    :ivar title: Optional display title selected for placement or filename suggestions.
    :ivar label: Optional Expression display label, separate from its title override.
    :ivar expression_type: Optional Expression classification such as translation.
    :ivar language_code: Optional language hint; structural projection supplies a display that may be a name rather than a code.
    :ivar primary_agents: Ordered agent display strings; projection-specific selection determines which agents appear.
    :ivar genres: Ordered genre display strings, without vocabulary validation.
    :ivar labels: Ordered operational label displays.
    :ivar identifiers: Ordered identifier display strings, without scheme or uniqueness validation at construction.
    :ivar extra: Additional producer-specific hints; the default is a fresh mutable dictionary.
    """

    expression_id: int | None = None
    work_id: int | None = None
    title: str | None = None
    label: str | None = None
    expression_type: str | None = None
    language_code: str | None = None
    primary_agents: tuple[str, ...] = ()
    genres: tuple[str, ...] = ()
    labels: tuple[str, ...] = ()
    identifiers: tuple[str, ...] = ()
    extra: StorageHintRecord = dataclasses.field(default_factory=dict)

    def to_mapping(self) -> MutableStorageHintRecord:
        """
        Convert every dataclass field to a new dictionary using dataclasses.asdict. Nested
        dataclasses and containers are recursively converted and other values are deep-copied; this
        is neither a shallow view nor a JSON serialization guarantee. Conversion/copy failures
        propagate.

        Example:
            >>> hints = ExpressionStorageHints(extra={"source": "catalogue"})
            >>> mapping = hints.to_mapping()
            >>> mapping["extra"] is hints.extra
            False
            >>> mapping["extra"]["source"]
            'catalogue'


        :return: New dictionary of all fields, retaining tuple/list container forms according to dataclasses.asdict.
        """
        return dataclasses.asdict(self)


@dataclasses.dataclass(frozen=True, slots=True)
class ManifestationStorageHints:
    """
    Carry edition, carrier, publication, and linked-file suggestions. Structural projection derives
    title from the first title link and file_formats from file display values, which may be
    filenames or lowercase extensions.

    Construction performs no field validation, normalization, or recursive freezing. Frozen
    attributes prevent reassignment; nested values such as extra remain mutable, and annotations do
    not coerce supplied containers.

    Example:
        >>> ManifestationStorageHints(format_detail="EPUB").format_detail
        'EPUB'


    :ivar manifestation_id: Optional catalogue Manifestation identifier, without a referential-integrity check.
    :ivar expression_id: Optional catalogue Expression identifier, without a referential-integrity check.
    :ivar title: Optional display title selected for placement or filename suggestions.
    :ivar edition_statement: Optional human-readable edition description.
    :ivar format_detail: Optional detailed Manifestation format text, separate from linked file displays.
    :ivar carrier_type: Optional Manifestation carrier classification such as ebook.
    :ivar publication_year: Optional publication year; no calendar-range validation is applied.
    :ivar primary_agents: Ordered agent display strings; projection-specific selection determines which agents appear.
    :ivar identifiers: Ordered identifier display strings, without scheme or uniqueness validation at construction.
    :ivar file_formats: Ordered format suggestions whose normalization depends on the producing projection.
    :ivar extra: Additional producer-specific hints; the default is a fresh mutable dictionary.
    """

    manifestation_id: int | None = None
    expression_id: int | None = None
    title: str | None = None
    edition_statement: str | None = None
    format_detail: str | None = None
    carrier_type: str | None = None
    publication_year: int | None = None
    primary_agents: tuple[str, ...] = ()
    identifiers: tuple[str, ...] = ()
    file_formats: tuple[str, ...] = ()
    extra: StorageHintRecord = dataclasses.field(default_factory=dict)

    def to_mapping(self) -> MutableStorageHintRecord:
        """
        Convert every dataclass field to a new dictionary using dataclasses.asdict. Nested
        dataclasses and containers are recursively converted and other values are deep-copied; this
        is neither a shallow view nor a JSON serialization guarantee. Conversion/copy failures
        propagate.

        Example:
            >>> hints = ManifestationStorageHints(extra={"source": "catalogue"})
            >>> mapping = hints.to_mapping()
            >>> mapping["extra"] is hints.extra
            False
            >>> mapping["extra"]["source"]
            'catalogue'


        :return: New dictionary of all fields, retaining tuple/list container forms according to dataclasses.asdict.
        """
        return dataclasses.asdict(self)


@dataclasses.dataclass(frozen=True, slots=True)
class ItemStorageHints:
    """
    Carry Item provenance and related WEMI hints for physical placement. Suggested keys and
    components remain advisory; a Store owns destination interpretation and publication policy.

    Construction performs no field validation, normalization, or recursive freezing. Frozen
    attributes prevent reassignment; nested values such as extra remain mutable, and annotations do
    not coerce supplied containers.

    Example:
        >>> ItemStorageHints(preferred_storage_key="books/5.epub").preferred_storage_key
        'books/5.epub'


    :ivar item_id: Optional catalogue Item identifier, without a referential-integrity check.
    :ivar manifestation_id: Optional catalogue Manifestation identifier, without a referential-integrity check.
    :ivar expression_id: Optional catalogue Expression identifier, without a referential-integrity check.
    :ivar work_id: Optional catalogue Work identifier; no existence or positivity check is made.
    :ivar title: Optional display title selected for placement or filename suggestions.
    :ivar canonical_title: Optional preferred Work title, distinct from an Expression title override.
    :ivar sort_title: Optional Work sorting title; no sort-key normalization is applied here.
    :ivar subtitle: Optional subtitle selected from the Manifestation before the Expression.
    :ivar item_type: Optional Item classification such as digital.
    :ivar item_location: Optional descriptive Item location, without Store address validation.
    :ivar inventory_code: Optional library inventory label for the Item.
    :ivar lifecycle_status: Optional Item lifecycle label; no transition policy is enforced.
    :ivar condition: Optional descriptive Item condition.
    :ivar source: Optional Item source category or provenance label.
    :ivar source_name: Optional original source name, usable as a filename-stem fallback.
    :ivar source_path: Optional source-path text, without path resolution or an existence check.
    :ivar primary_agents: Ordered agent display strings; projection-specific selection determines which agents appear.
    :ivar series: Ordered series display strings usable as a folder fallback.
    :ivar genres: Ordered genre display strings, without vocabulary validation.
    :ivar subjects: Ordered subject display strings, without vocabulary validation.
    :ivar languages: Ordered language displays, which need not be standardized language codes.
    :ivar labels: Ordered operational label displays.
    :ivar tags: Ordered descriptive tag displays.
    :ivar attachment_roles: Ordered role suggestions from linked files and images.
    :ivar digital_asset_kinds: Ordered media-category, MIME-type, or extension suggestions from linked Assets.
    :ivar replica_modes: Ordered Replica mode strings, without policy validation.
    :ivar file_formats: Ordered format suggestions whose normalization depends on the producing projection.
    :ivar preferred_folder_tokens: Suggested path components in placement order; no filesystem sanitization is applied.
    :ivar preferred_filename_stem: Optional suggested basename without an added extension; no filename policy is enforced.
    :ivar preferred_storage_key: Optional opaque key suggestion; it is not validated, reserved, or checked for existence.
    :ivar extra: Additional producer-specific hints; the default is a fresh mutable dictionary.
    """

    item_id: int | None = None
    manifestation_id: int | None = None
    expression_id: int | None = None
    work_id: int | None = None
    title: str | None = None
    canonical_title: str | None = None
    sort_title: str | None = None
    subtitle: str | None = None
    item_type: str | None = None
    item_location: str | None = None
    inventory_code: str | None = None
    lifecycle_status: str | None = None
    condition: str | None = None
    source: str | None = None
    source_name: str | None = None
    source_path: str | None = None
    primary_agents: tuple[str, ...] = ()
    series: tuple[str, ...] = ()
    genres: tuple[str, ...] = ()
    subjects: tuple[str, ...] = ()
    languages: tuple[str, ...] = ()
    labels: tuple[str, ...] = ()
    tags: tuple[str, ...] = ()
    attachment_roles: tuple[str, ...] = ()
    digital_asset_kinds: tuple[str, ...] = ()
    replica_modes: tuple[str, ...] = ()
    file_formats: tuple[str, ...] = ()
    preferred_folder_tokens: tuple[str, ...] = ()
    preferred_filename_stem: str | None = None
    preferred_storage_key: str | None = None
    extra: StorageHintRecord = dataclasses.field(default_factory=dict)

    def to_mapping(self) -> MutableStorageHintRecord:
        """
        Convert every dataclass field to a new dictionary using dataclasses.asdict. Nested
        dataclasses and containers are recursively converted and other values are deep-copied; this
        is neither a shallow view nor a JSON serialization guarantee. Conversion/copy failures
        propagate.

        Example:
            >>> hints = ItemStorageHints(extra={"source": "catalogue"})
            >>> mapping = hints.to_mapping()
            >>> mapping["extra"] is hints.extra
            False
            >>> mapping["extra"]["source"]
            'catalogue'


        :return: New dictionary of all fields, retaining tuple/list container forms according to dataclasses.asdict.
        """
        return dataclasses.asdict(self)


StoragePlacementHints: TypeAlias = (
    WorkStorageHints
    | ExpressionStorageHints
    | ManifestationStorageHints
    | ItemStorageHints
    | StorageHintRecord
)


@runtime_checkable
class StorageHintProvider(Protocol):
    """
    Describe an object that supplies an already projected placement value. Runtime protocol checks
    establish member presence, not return-type correctness or successful execution. Hint dataclasses
    expose to_mapping rather than this provider method.

    Example:
        >>> isinstance(WorkStorageHints(), StorageHintProvider)
        False
    """

    def storage_hints(self) -> StoragePlacementHints:
        """
        Supply a recognized hint dataclass or a storage hint mapping. Implementations own any
        metadata reads and errors; derive_storage_hints suppresses Exceptions from this call, but
        direct callers receive the implementation behavior.

        Example:
            >>> hints = provider.storage_hints()  # doctest: +SKIP


        :return: Advisory placement hints; no destination allocation or reservation is implied.
        """
        ...


@runtime_checkable
class StorageHintMetadataSource(Protocol):
    """
    Describe the relation-access seam used by structural WEMI projections. A matching object also
    needs the relevant item, work, manifestation, or expression attribute for dispatch. Runtime
    protocol checks do not validate relation contents or their lifetime.

    Example:
        >>> from types import SimpleNamespace
        >>> source = SimpleNamespace(get_relation_links=lambda relation: ())
        >>> isinstance(source, StorageHintMetadataSource)
        True
    """

    def get_relation_links(self, relation: str) -> Iterable[object]:
        """
        Expose ordered links for one named metadata relation. Projection expects each link to offer
        target and optionally primary attributes. Implementations choose whether reads are lazy,
        repeatable, or capable of raising; this protocol provides no snapshot.

        Example:
            >>> links = metadata.get_relation_links("works")  # doctest: +SKIP


        :param relation: Relation collection name understood by the source, such as works, agents, or files.
        :return: Iterable of relation-link objects; projection helpers consume it into a list.
        """
        ...


StorageHintSource: TypeAlias = (
    StoragePlacementHints | StorageHintProvider | StorageHintMetadataSource
)


__all__ = [
    "ExpressionStorageHints",
    "ItemStorageHints",
    "ManifestationStorageHints",
    "MutableStorageHintRecord",
    "StorageHintMetadataSource",
    "StorageHintProvider",
    "StorageHintRecord",
    "StorageHintScalar",
    "StorageHintSource",
    "StorageHintValue",
    "StoragePlacementHints",
    "WorkStorageHints",
]
