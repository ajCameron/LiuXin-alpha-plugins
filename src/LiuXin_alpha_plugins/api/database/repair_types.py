"""
Encode database scalar values losslessly in versioned Catalog repair receipts.
"""

__stability__ = "stable"

from typing import Literal, NotRequired, TypedDict


class PhysicalReference(TypedDict):
    """
    One physical inbound constraint or polymorphic reference declaration.

    Column order matters for composite foreign keys. An external schema is
    reported for refusal by Catalog; the database layer does not choose repairs.
    """

    table: str
    columns: list[str]
    target_columns: list[str]
    external_schema: str | None
    kind: Literal["foreign_key", "polymorphic"]
    type_column: NotRequired[str]
