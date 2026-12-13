"""Check the root exception and the database exceptions' behaviour."""

import logging
import pickle

import pytest

from LiuXin_alpha_plugins import errors
from LiuXin_alpha_plugins.api import database
from LiuXin_alpha_plugins.api.database import errors as database_errors


def test_root_exception_has_one_identity():
    assert database_errors.LiuXinException is errors.LiuXinException
    assert database.LiuXinException is errors.LiuXinException
    assert issubclass(database_errors.LiuXinDatabaseException, errors.LiuXinException)


def test_driver_error_does_not_log_when_constructed(caplog):
    with caplog.at_level(logging.DEBUG):
        database_errors.DatabaseDriverError("driver missing")
    assert caplog.records == []


@pytest.mark.parametrize(
    "error, text",
    [
        (database_errors.DatabaseDriverError("driver missing"), "'driver missing'"),
        (database_errors.DatabaseDriverError(), ""),
        (database_errors.DatabaseIntegrityError("Run: repair"), "Run: repair"),
    ],
)
def test_database_errors_render_and_pickle(error, text):
    assert str(error) == text
    copy = pickle.loads(pickle.dumps(error))
    assert type(copy) is type(error)
    assert copy.argument == error.argument
    assert str(copy) == text
