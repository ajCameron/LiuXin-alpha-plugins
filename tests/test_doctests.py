"""Run the docstring examples of every installed SDK module."""

import doctest
import importlib
import pkgutil

import pytest

import LiuXin_alpha_plugins

# These modules' examples call LiuXin-alpha helpers (for example
# default_column_metadata) and only run in the application's test suite.
HOST_EXAMPLES = {
    "LiuXin_alpha_plugins.api.database.columns",
    "LiuXin_alpha_plugins.api.database.identities",
    "LiuXin_alpha_plugins.api.database.portable_macros_api",
    "LiuXin_alpha_plugins.api.providers.models",
    "LiuXin_alpha_plugins.api.storage.backends",
}

MODULES = sorted(
    info.name
    for info in pkgutil.walk_packages(
        LiuXin_alpha_plugins.__path__, f"{LiuXin_alpha_plugins.__name__}."
    )
)


@pytest.mark.parametrize("name", [m for m in MODULES if m not in HOST_EXAMPLES])
def test_module_examples_run(name):
    module = importlib.import_module(name)
    runner = doctest.DocTestRunner(optionflags=doctest.ELLIPSIS)
    report: list[str] = []
    for test in doctest.DocTestFinder().find(module, name):
        runner.run(test, out=report.append)
    assert runner.summarize(verbose=False).failed == 0, "".join(report)
