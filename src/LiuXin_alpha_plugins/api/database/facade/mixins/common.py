"""
Define the repairs that a facade can make to the fixed rows every catalogue needs.
"""

from __future__ import annotations

__stability__ = "experimental"
import abc


class DatabaseRatingMixinAPI(abc.ABC):
    """
    Repair the fixed rating scale.
    """

    @abc.abstractmethod
    def check_rating_table(self) -> None:
        """
        Restore the standard ratings, from 0 to 5 in steps of a half.

        They use IDs 1 to 11. Missing ones are added and incorrect ones corrected; rows
        with other IDs are left alone.


        :return: None.
        :raises ValueError: If a stored rating is text that is not a number.
        :raises TypeError: If a stored rating is not a number at all.
        """


class DatabaseNullRowsMixinAPI(abc.ABC):
    """
    Repair the rows with ID 0, which stand for "none" or "unknown".
    """

    @abc.abstractmethod
    def ensure_null_rows(self) -> None:
        """
        Restore the "none" rows for series and for publishers.


        :return: None.
        """
