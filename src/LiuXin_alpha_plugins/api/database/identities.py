"""
Describe columns whose simplified values identify a row, such as a tag's name.
"""

from __future__ import annotations

__stability__ = "stable"

from dataclasses import dataclass

from LiuXin_alpha_plugins.api.database.normalization import ColumnNormalizationProfile


@dataclass(frozen=True, slots=True)
class NormalizedIdentitySpec:
    """
    Describe a display column whose derived key identifies rows within a scope.

    table/value_column select stored display data; identity_column names its derived key
    and normalization_profile chooses the transformation. scope_columns narrows
    equality, for example to a genre parent. unique requests uniqueness from
    schema/macro consumers rather than enforcing it during construction. The frozen
    slotted dataclass validates basic name relationships only; supplied containers are
    not copied or deep-frozen.

    Example:
        >>> spec = default_normalized_identity_spec("genres", "genre")
        >>> spec.scope_columns
        ('genre_parent_id',)
    """

    table: str
    value_column: str
    identity_column: str
    normalization_profile: ColumnNormalizationProfile
    scope_columns: tuple[str, ...] = ()
    unique: bool = True

    def __post_init__(self) -> None:
        """
        Reject blank name representations, repeated scopes and identical value/key
        columns.

        Blank checks use str(value).strip(), so they do not enforce actual string types
        or strip surrounding whitespace in the stored names. Scope duplicate checks use
        set membership; the profile and unique flag are not validated here.

        Example:
            >>> spec = NormalizedIdentitySpec(
            ...     "tags", "tag", "tag_key", ColumnNormalizationProfile.TAG_SEARCH_TERM
            ... )
            >>> spec.unique
            True


        :return: None; validation does not alter or normalize stored fields.
        :raises ValueError: A name representation is blank, scope columns repeat, or
            value and identity columns compare equal.
        :raises TypeError: A supplied scope entry cannot be hashed for duplicate
            checking.
        """

        fields = (
            self.table,
            self.value_column,
            self.identity_column,
            *self.scope_columns,
        )

        if any(not str(value).strip() for value in fields):
            raise ValueError("Normalized identity names cannot be blank.")

        if len(set(self.scope_columns)) != len(self.scope_columns):
            raise ValueError("Normalized identity scope columns cannot repeat.")

        if self.value_column == self.identity_column:
            raise ValueError("The display and derived identity columns must differ.")
