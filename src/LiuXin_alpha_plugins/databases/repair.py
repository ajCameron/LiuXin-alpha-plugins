"""
Helpers for repairing stored database values.
"""

from __future__ import annotations

__stability__ = "stable"


import base64
from datetime import date, datetime, time
from decimal import Decimal


def repair_json_scalar(value: object) -> dict[str, str]:
    """
    Turn a database value that JSON cannot hold into one that it can.

    Dates, decimals and bytes become dictionaries that name their type, so nothing is
    lost. Pass this as ``default`` to :func:`json.dumps` when recording a repair.


    :param value: Value to convert.
    :return: The converted value.
    :raises TypeError: If the value is of any other kind.
    """
    if isinstance(value, (datetime, date, time)):
        return {"$type": type(value).__name__, "iso": value.isoformat()}
    if isinstance(value, Decimal):
        return {"$type": "decimal", "value": str(value)}
    if isinstance(value, (bytes, bytearray, memoryview)):
        return {
            "$type": "bytes",
            "base64": base64.b64encode(bytes(value)).decode("ascii"),
        }
    raise TypeError(f"Unsupported repair receipt value: {type(value).__name__}")


__all__ = [
    "repair_json_scalar",
]
