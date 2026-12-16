"""Inherited conversion defaults; workspace execution is supplied by the host."""

from __future__ import annotations

from LiuXin_alpha_plugins.api.conversion_values import (
    LegacyConversionOption as LegacyConversionOption,
)
from LiuXin_alpha_plugins.api.conversion_values import (
    OptionRecommendation as OptionRecommendation,
)

__stability__ = "experimental"
__license__ = "GPL-3.0-only"
__copyright__ = "Kovid Goyal and calibre contributors; extracted via LiuXin-alpha"
import typing as _typing
from typing import Any

from LiuXin_alpha_plugins.application import PluginBase as Plugin
from LiuXin_alpha_plugins.application import _translate as _

six_unicode = unicode = str


class DummyReporter:
    """
    When we don't want to define a reporter.

    Example:
        Exercise DummyReporter through a consuming regression::

            python -m pytest -q tests/plugins/test_plugin_base.py
    """

    def __init__(self: _typing.Self) -> None:
        """
        Initialize and validate the dummyreporter state.

        Example:
            Exercise DummyReporter.  init   through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: None; validated state is stored on the receiving object.
        """
        self.cancel_requested = False

    def __call__(self: _typing.Self, percent: _typing.Any, msg: str = "") -> None:
        """
        Perform the call operation under explicit file-format and conversion rules.

        Example:
            Exercise DummyReporter.  call   through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param percent: Value supplied for percent under the utility contract.
        :param msg: Value supplied for msg under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        pass


class InputFormatPluginBase(Plugin):
    """
    InputFormatPlugins are responsible for converting a document into HTML+OPF+CSS+etc. T he results of the conversion *must* be encoded in UTF-8. The main action happens in :meth:`convert`.

    Example:
        Exercise InputFormatPlugin through a consuming regression::

            python -m pytest -q tests/plugins/test_plugin_base.py
    """

    type = _("Conversion Input")
    can_be_disabled = False
    supported_platforms = ["windows", "osx", "linux"]
    file_types = set([])
    is_image_collection = False
    core_usage = 1
    for_viewer = False
    output_encoding = "utf-8"
    common_options = {
        OptionRecommendation(
            name="input_encoding",
            recommended_value=None,
            level=OptionRecommendation.LOW,
            option_help=_(
                "Specify the character encoding of the input document. If set this option will override any encoding declared by the document itself. Particularly useful for documents that do not declare an encoding or that have erroneous encoding declarations."
            ),
        )
    }
    options = set([])
    recommendations = set([])

    def __init__(self: _typing.Self, *args: _typing.Any) -> None:
        """
        Initialize and validate the inputformatplugin state.

        Example:
            Exercise InputFormatPlugin.  init   through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param args: Positional values forwarded to the compatibility implementation.
        :return: None; validated state is stored on the receiving object.
        """
        Plugin.__init__(self, *args)
        self.report_progress = DummyReporter()

    def get_images(self: _typing.Self) -> None:
        """
        Return a list of absolute paths to the images, if this input plugin represents an image collection.

        Example:
            Exercise InputFormatPlugin.get images through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError()

    def convert(
        self: _typing.Self,
        stream: _typing.Any,
        options: _typing.Any,
        file_ext: _typing.Any,
        log: _typing.Any,
        accelerators: _typing.Any,
    ) -> None:
        """
        This method must be implemented in sub-classes - returning a path to a created OPF file or an :class:`OEBBook`.

        Example:
            Exercise InputFormatPlugin.convert through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param stream: Input or output stream wrapped by the terminal or compatibility
            layer.
        :param options: Value supplied for options under the utility contract.
        :param file_ext: Value supplied for file ext under the utility contract.
        :param log: Value supplied for log under the utility contract.
        :param accelerators: Value supplied for accelerators under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError

    def __call__(
        self: _typing.Self,
        stream: _typing.Any,
        options: _typing.Any,
        file_ext: _typing.Any,
        log: _typing.Any,
        accelerators: _typing.Any,
        output_dir: _typing.Any,
    ) -> _typing.Any:
        """
        Calls convert with the stream after changing the current working dir to the output_dir.

        Example:
            Exercise InputFormatPlugin.  call   through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param stream: Input or output stream wrapped by the terminal or compatibility
            layer.
        :param options: Value supplied for options under the utility contract.
        :param file_ext: Value supplied for file ext under the utility contract.
        :param log: Value supplied for log under the utility contract.
        :param accelerators: Value supplied for accelerators under the utility contract.
        :param output_dir: Value supplied for output dir under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        return self._require_runtime().conversion_InputFormatPlugin_call(
            self, stream, options, file_ext, log, accelerators, output_dir
        )

    def postprocess_book(
        self: _typing.Self, oeb: _typing.Any, opts: _typing.Any, log: _typing.Any
    ) -> None:
        """
        Called to allow the input plugin to perform postprocessing after the book has been parsed.

        Example:
            Exercise InputFormatPlugin.postprocess book through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param oeb: Value supplied for oeb under the utility contract.
        :param opts: Value supplied for opts under the utility contract.
        :param log: Value supplied for log under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        pass

    def specialize(
        self: _typing.Self,
        oeb: _typing.Any,
        opts: _typing.Any,
        log: _typing.Any,
        output_fmt: _typing.Any,
    ) -> None:
        """
        Called to allow the input plugin to specialize the parsed book for a particular output format.

        Example:
            Exercise InputFormatPlugin.specialize through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param oeb: Value supplied for oeb under the utility contract.
        :param opts: Value supplied for opts under the utility contract.
        :param log: Value supplied for log under the utility contract.
        :param output_fmt: Value supplied for output fmt under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        pass

    def gui_configuration_widget(
        self: _typing.Self,
        parent: _typing.Any,
        get_option_by_name: _typing.Any,
        get_option_help: _typing.Any,
        db: _typing.Any,
        book_id: _typing.Any = None,
    ) -> None:
        """
        Called to create the widget used for configuring this plugin in the calibre GUI.

        Example:
            Exercise InputFormatPlugin.gui configuration widget through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param parent: Value supplied for parent under the utility contract.
        :param get_option_by_name: Value supplied for get option by name under the utility
            contract.
        :param get_option_help: Value supplied for get option help under the utility
            contract.
        :param db: Value supplied for db under the utility contract.
        :param book_id: Value supplied for book id under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError(
            "This is a interface problem. The code for this has been moved to LiuXin.interfaces.gui_common.customize"
        )


class OutputFormatPluginBase(Plugin):
    oeb: Any
    "\n    OutputFormatPlugins are responsible for converting an OEB document (OPF+HTML) into an output ebook.\n\n    Example:\n        Exercise OutputFormatPlugin through a consuming regression::\n\n            python -m pytest -q tests/plugins/test_plugin_base.py\n    "
    type = _("Conversion Output")
    can_be_disabled = False
    supported_platforms = ["windows", "osx", "linux"]
    file_type = None
    common_options = {
        OptionRecommendation(
            name="pretty_print",
            recommended_value=False,
            level=OptionRecommendation.LOW,
            option_help=_(
                "If specified, the output plugin will try to create output that is as human readable as possible. May not have any effect for some output plugins."
            ),
        )
    }
    options = set([])
    recommendations = set([])

    @property
    def description(self: _typing.Self) -> _typing.Any:
        """
        Description for the plugin.

        Example:
            Exercise OutputFormatPlugin.description through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        return _("Convert ebooks to the %s format") % self.file_type

    def __init__(self: _typing.Self, *args: _typing.Any) -> None:
        """
        Initialize and validate the outputformatplugin state.

        Example:
            Exercise OutputFormatPlugin.  init   through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param args: Positional values forwarded to the compatibility implementation.
        :return: None; validated state is stored on the receiving object.
        """
        Plugin.__init__(self, *args)
        self.report_progress = DummyReporter()

    def convert(
        self: _typing.Self,
        oeb_book: _typing.Any,
        output: _typing.Any,
        input_plugin: _typing.Any,
        opts: _typing.Any,
        log: _typing.Any,
    ) -> None:
        """
        Render the contents of `oeb_book` (an instance of :class:`LiuXin.file_formats.oeb.OEBBook`) to the output.

        Example:
            Exercise OutputFormatPlugin.convert through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param oeb_book: Value supplied for oeb book under the utility contract.
        :param output: Value supplied for output under the utility contract.
        :param input_plugin: Value supplied for input plugin under the utility contract.
        :param opts: Value supplied for opts under the utility contract.
        :param log: Value supplied for log under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError

    @property
    def is_periodical(self: _typing.Self) -> bool:
        """
        Is the file registered as a periodical?

        Example:
            Exercise OutputFormatPlugin.is periodical through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: True when the documented condition holds; otherwise False.
        """
        return self.oeb.metadata.publication_type and six_unicode(
            self.oeb.metadata.publication_type[0]
        ).startswith("periodical:")

    def specialize_css_for_output(
        self: _typing.Self,
        log: _typing.Any,
        opts: _typing.Any,
        item: _typing.Any,
        stylizer: _typing.Any,
    ) -> None:
        """
        Can be used to make changes to the css during the CSS flattening process.

        Example:
            Exercise OutputFormatPlugin.specialize css for output through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param log: Value supplied for log under the utility contract.
        :param opts: Value supplied for opts under the utility contract.
        :param item: Value supplied for item under the utility contract.
        :param stylizer: Value supplied for stylizer under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        pass

    def gui_configuration_widget(
        self: _typing.Self,
        parent: _typing.Any,
        get_option_by_name: _typing.Any,
        get_option_help: _typing.Any,
        db: _typing.Any,
        book_id: _typing.Any = None,
    ) -> None:
        """
        Called to create the widget used for configuring this plugin in the calibre GUI.

        Example:
            Exercise OutputFormatPlugin.gui configuration widget through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param parent: Value supplied for parent under the utility contract.
        :param get_option_by_name: Value supplied for get option by name under the utility
            contract.
        :param get_option_help: Value supplied for get option help under the utility
            contract.
        :param db: Value supplied for db under the utility contract.
        :param book_id: Value supplied for book id under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError(
            "Method logic has been moved to LiuXin.interface.gui_common.customize"
        )
