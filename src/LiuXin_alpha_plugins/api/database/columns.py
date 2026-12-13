"""
Shared plugin contract values; no host assembly.
"""

from __future__ import annotations

__stability__ = "stable"

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import cast

from LiuXin_alpha_plugins.api.database.column_types import (
    ColumnOptions,
    ColumnOptionValue,
)
from LiuXin_alpha_plugins.api.database.normalization import (
    ColumnEmptyValuePolicy,
    ColumnMergePolicy,
    ColumnNormalizationProfile,
    ColumnSemanticRole,
    ColumnValidationProfile,
)


# Todo: This is not feeling like an API thing. Probably we just need a stub with NotImplementedError
def _freeze_column_option_value(
    value: object,
    *,
    path: str,
) -> ColumnOptionValue:
    """
    Validate one option subtree and return an immutable copy of its containers.

    Accept exact built-in str/int/bool/None and finite floats. Mapping keys must be
    exact strings; mappings become MappingProxyType over new dictionaries. Sequences
    other than strings/bytes/bytearray/memoryview become tuples. Unsupported objects and
    non-finite numbers are rejected. Cycles have no special detection and can exhaust
    recursion.

    Example:
        >>> value = _freeze_column_option_value({"sizes": [1, 2]}, path="options")
        >>> value["sizes"]
        (1, 2)

    :param value: JSON-like scalar, mapping or non-text sequence to freeze.
    :param path: Diagnostic path extended with mapping keys and sequence indexes.
    :return: An accepted scalar, a read-only mapping copy, or a tuple of recursively
        frozen values.
    :raises TypeError: A key or value has an unsupported type.
    :raises ValueError: A float is NaN or infinite.
    """

    if value is None or type(value) in {str, int, bool}:
        return cast(str | int | bool | None, value)

    if type(value) is float:
        if not math.isfinite(value):
            raise ValueError(f"{path} must not contain NaN or infinity")
        return value

    if isinstance(value, Mapping):
        mapping = cast(Mapping[object, object], value)
        frozen: dict[str, ColumnOptionValue] = {}
        for key, item in mapping.items():
            if type(key) is not str:
                raise TypeError(f"{path} keys must be strings")
            frozen[key] = _freeze_column_option_value(
                item,
                path=f"{path}.{key}",
            )
        return MappingProxyType(frozen)

    if isinstance(value, Sequence) and not isinstance(
        value,
        (str, bytes, bytearray, memoryview),
    ):
        return tuple(
            _freeze_column_option_value(item, path=f"{path}[{index}]")
            for index, item in enumerate(value)
        )

    raise TypeError(f"{path} contains unsupported value type {type(value).__name__!r}")


# Todo: Likewise stub. NotImplementedError
def freeze_column_options(
    options: object | None,
    *,
    field_name: str = "options",
) -> ColumnOptions:
    """
    Validate an option mapping and deeply copy its containers into immutable forms.

    Nested dictionaries and sequences are recursively copied, so subsequent mutation of
    supplied containers does not change the result. Scalar subclasses, non-string keys,
    sets and non-finite floats are rejected by the recursive validator.

    Example:
        >>> raw = {"sizes": [1, 2]}
        >>> frozen = freeze_column_options(raw)
        >>> raw["sizes"].append(3)
        >>> frozen["sizes"]
        (1, 2)


    :param options: Option mapping or None, which means an empty mapping.
    :param field_name: Root name included in nested validation error messages.
    :return: Read-only string-keyed mapping containing only accepted immutable option
        values.
    :raises TypeError: The root is not a mapping or a nested key/value type is
        unsupported.
    :raises ValueError: A nested float is NaN or infinite.
    """

    if options is None:
        options = {}
    if not isinstance(options, Mapping):
        raise TypeError(f"{field_name} must be a mapping")
    frozen = _freeze_column_option_value(
        cast(Mapping[object, object], options),
        path=field_name,
    )
    assert isinstance(frozen, Mapping)
    return frozen


@dataclass(frozen=True, slots=True)
class ColumnMetadata:
    """
    Hold the semantic and writer policy for one physical database column.

    This frozen, slotted dataclass stores table/column names, case sensitivity, role,
    normalization/comparison, empty-value, merge and validation policies. Construction
    deep-freezes both option maps; it does not independently validate the other fields,
    compare values or enforce database constraints.

    Example:
        >>> metadata = default_column_metadata("tags", "tag")
        >>> metadata.semantic_role is ColumnSemanticRole.TAXONOMY_TERM
        True
    """

    table: str
    column: str
    case_sensitive: bool
    semantic_role: ColumnSemanticRole
    normalization_profile: ColumnNormalizationProfile
    comparison_column: str | None
    empty_value_policy: ColumnEmptyValuePolicy
    merge_policy: ColumnMergePolicy
    validation_profile: ColumnValidationProfile
    formatting_options: ColumnOptions = field(
        default_factory=lambda: MappingProxyType({})
    )
    display_options: ColumnOptions = field(default_factory=lambda: MappingProxyType({}))

    def __post_init__(self) -> None:
        """
        Replace both presentation option maps with validated immutable copies.

        Use object.__setattr__ during frozen-dataclass initialization. Invalid nested
        values fail construction; no validation of the other policy fields occurs here.

        Example:
            >>> from dataclasses import replace
            >>> metadata = replace(
            ...     default_column_metadata("works", "work_title"),
            ...     display_options={"sizes": [1, 2]},
            ... )
            >>> metadata.display_options["sizes"]
            (1, 2)


        :return: None; formatting_options is frozen first, followed by display_options.
        :raises TypeError: An option map contains an unsupported key/value type.
        :raises ValueError: An option map contains a non-finite float.
        """

        object.__setattr__(
            self,
            "formatting_options",
            freeze_column_options(
                self.formatting_options,
                field_name="formatting_options",
            ),
        )
        object.__setattr__(
            self,
            "display_options",
            freeze_column_options(
                self.display_options,
                field_name="display_options",
            ),
        )
