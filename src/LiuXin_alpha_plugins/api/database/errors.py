"""
Shared plugin contract values; no host assembly.
"""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


# Todo: This is NOT a API thing... just have a NotImplementedError instead?
def _log_exception_message(message: object) -> None:
    if message is not None:
        logger.error("%s", message)



# Todo: Errggggggghhhhhhhhhh. Seperate Exceptions module? LiuXin_alpha_exceptions? Might be judged. Least bad option.
class LiuXinException(Exception):
    """
    Base LiuXin exception - should be at the root of every exception.

    Example:
        Exercise LiuXinException through a consuming regression::

            python -m pytest -q tests/surfaces/test_surface_read_errors.py
    """


class LiuXinDatabaseException(LiuXinException):
    """
    Base LiuXin database exception - should be at the root of every database exception.

    Example:
        Exercise LiuXinDatabaseException through a consuming regression::

            python -m pytest -q tests/surfaces/test_surface_read_errors.py
    """

    pass


class DatabaseIntegrityError(LiuXinDatabaseException):
    """
    Something has brought the database into a compromised state.

    Example:
        Exercise DatabaseIntegrityError through a consuming regression::

            python -m pytest -q tests/surfaces/test_surface_read_errors.py
    """

    def __init__(self, argument: object) -> None:
        """
        Initialize and validate the databaseintegrityerror state.

        Example:
            Exercise DatabaseIntegrityError.  init   through a consuming regression::

                python -m pytest -q tests/surfaces/test_surface_read_errors.py


        :param argument: Value supplied for argument under the utility contract.
        :return: None; validated state is stored on the receiving object.
        """
        if argument is not None:
            self.argument = argument
        else:
            self.argument = None

    def __str__(self) -> str:
        """
        Display the message verbatim, preserving executable recovery commands.

        Example:
            Exercise displayed recovery commands through a consuming regression::

                python -m pytest -q tests/databases/test_database_rereview_contracts.py


        :return: Human-readable text without repr escaping.
        """
        return str(self.argument)


class DatabaseDriverError(LiuXinDatabaseException):
    """
    Attempting to load a database driver has failed.

    Example:
        Exercise DatabaseDriverError through a consuming regression::

            python -m pytest -q tests/surfaces/test_surface_read_errors.py
    """

    def __init__(self, argument: object = None) -> None:
        """
        Initialize and validate the databasedrivererror state.

        Example:
            Exercise DatabaseDriverError.  init   through a consuming regression::

                python -m pytest -q tests/surfaces/test_surface_read_errors.py


        :param argument: Value supplied for argument under the utility contract.
        :return: None; validated state is stored on the receiving object.
        """
        if argument is not None:
            self.argument = argument
            if argument is not None:
                _log_exception_message(self.argument)
        else:
            pass

    def __str__(self) -> str:
        """
        Perform the str operation under explicit file-format and conversion rules.

        Example:
            Exercise DatabaseDriverError.  str   through a consuming regression::

                python -m pytest -q tests/surfaces/test_surface_read_errors.py


        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        return repr(self.argument)
