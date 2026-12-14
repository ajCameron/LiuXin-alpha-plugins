"""
Helpers built on the database schema values.
"""

from __future__ import annotations

__stability__ = "stable"


from dataclasses import make_dataclass
from typing import Any, Optional

from LiuXin_alpha_plugins.api.database.schema import StorageTableSpec


def build_row_dataclass_for_table(spec: StorageTableSpec) -> type:
    """
    Generate a mutable slotted value dataclass from the supplied column sequence.

    Use int/float/bytes/str for INTEGER/REAL/BLOB/TEXT affinity, wrapping nullable
    fields in Optional; all other affinities become Any. These are annotations, not
    runtime value validators. Unknown nullability also produces Optional. Nullability
    alone does not give a default. Only supplied literal defaults (has_default with
    no default_sql or identity) pass default_value to dataclasses. Native SQL defaults
    and identity generation stay server-side; fields are not reordered.
    Invalid/duplicate field names, unsuitable defaults and required
    fields following defaulted ones propagate factory errors.

    The generated class has no database connection or persistence methods.

    Example:
        >>> from LiuXin_alpha_plugins.api.database.schema import (
        ...     RelationKind,
        ...     StorageColumnSpec,
        ...     StorageTableSpec,
        ... )
        >>> spec = StorageTableSpec(
        ...     "work_values",
        ...     RelationKind.TABLE,
        ...     (StorageColumnSpec("count", 0, affinity="INTEGER", nullable=False),),
        ... )
        >>> ValueRow = build_row_dataclass_for_table(spec)
        >>> ValueRow(count=3).count, ValueRow.__name__
        (3, 'WorkValuesRow')


    :param spec: Table description whose column names, order, affinities, nullability
        and literal defaults define fields.
    :return: New class on each call, named from capitalized underscore-separated
        table-name parts plus Row.
    :raises TypeError: Dataclass field names or ordering are invalid.
    :raises ValueError: A field default is unsuitable for a dataclass.
    """
    dc_fields: list[tuple[str, object] | tuple[str, object, Any]] = []

    for col in spec.columns:
        py_type: object = Any
        affinity = (col.affinity or "").upper()

        if affinity == "INTEGER":
            py_type = Optional[int] if col.nullable is not False else int
        elif affinity == "REAL":
            py_type = Optional[float] if col.nullable is not False else float
        elif affinity == "BLOB":
            py_type = Optional[bytes] if col.nullable is not False else bytes
        elif affinity == "TEXT":
            py_type = Optional[str] if col.nullable is not False else str
        else:
            py_type = Any

        if col.has_default and col.default_sql is None and not col.identity:
            dc_fields.append((col.name, py_type, col.default_value))
        else:
            dc_fields.append((col.name, py_type))

    cls_name = "".join(part.capitalize() for part in spec.name.split("_")) + "Row"
    return make_dataclass(cls_name, dc_fields, slots=True, frozen=False)


__all__ = [
    "build_row_dataclass_for_table",
]
