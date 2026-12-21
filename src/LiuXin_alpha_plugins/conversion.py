"""
Provide the calibre-style base classes for ebook conversion plugins.

A conversion has two halves. An :class:`InputFormatPluginBase` turns a book into a
folder of HTML, CSS and images described by an OPF file.
An :class:`OutputFormatPluginBase` turns that into a book in another format. The host
supplies the working folder, the transforms in between and the choice of plugins.

For new code, consider the provider classes in
``LiuXin_alpha_plugins.formats.conversion`` first; these bases are for plugins that
follow calibre's design.
"""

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
    Stand in for a progress reporter by ignoring every report.


    :ivar cancel_requested: Always False here. A real reporter sets this when the user
        cancels.
    """

    def __init__(self: _typing.Self) -> None:
        """
        Start with no cancellation requested.


        :return: None.
        """
        self.cancel_requested = False

    def __call__(self: _typing.Self, percent: _typing.Any, msg: str = "") -> None:
        """
        Accept a progress report and discard it.


        :param percent: Progress as a fraction from 0 to 1.
        :param msg: Text describing the current activity.
        :return: None.
        """
        pass


class InputFormatPluginBase(Plugin):
    """
    Unpack one or more ebook formats into HTML, CSS, images and an OPF file.

    Subclasses set ``file_types`` and implement :meth:`convert`. The text they write
    must be UTF-8 unless ``output_encoding`` says otherwise. The host runs the plugin by
    calling the instance, which prepares the working folder first.


    :ivar file_types: Extensions this plugin reads, lower case and without dots.
    :ivar is_image_collection: True for formats that are only a series of pictures, such
        as comics. Such a plugin must also implement :meth:`get_images`.
    :ivar core_usage: Number of CPU cores the plugin uses; -1 means all of them.
    :ivar for_viewer: Set to True by an ebook viewer that is preparing a book for
        display, not for conversion.
    :ivar output_encoding: Encoding of the files :meth:`convert` creates, or None if the
        plugin leaves the encoding as it found it.
    :ivar common_options: Options shared by every input plugin. Do not override.
    :ivar options: This plugin's own options, as :class:`OptionRecommendation` objects.
    :ivar recommendations: Values this plugin suggests for options that belong to other
        parts of the conversion, as ``(name, value, level)`` tuples.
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
        Create the plugin with a progress reporter that ignores reports.


        :param args: The plugin's ZIP path, or None, as for ``PluginBase``.
        :return: None.
        """
        Plugin.__init__(self, *args)
        self.report_progress = DummyReporter()

    def get_images(self: _typing.Self) -> None:
        """
        List the pictures in an image collection, in reading order.

        Implement this when ``is_image_collection`` is true. It is called
        after :meth:`convert`.


        :return: Absolute paths of the images. The None annotation describes only this
            placeholder.
        :raises NotImplementedError: Unless a subclass overrides this.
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
        Unpack a book into the current working directory.

        Subclasses must override this. Write files relative to the current directory,
        which the host has already emptied. Do not close ``stream``.


        :param stream: Open binary file holding the book.
        :param options: Conversion options as attributes. Assigning to them affects the
            rest of the conversion.
        :param file_ext: Extension of the book, always one of ``file_types``.
        :param log: Conversion log.
        :param accelerators: Optional faster helpers offered by the host, keyed by name.
        :return: Path of the OPF file created, or an already parsed OEB book. The None
            annotation describes only this placeholder.
        :raises NotImplementedError: Unless a subclass overrides this.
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
        Convert a book into a folder, deleting the folder's current contents first.

        The host makes ``output_dir`` the current directory, empties it and
        calls :meth:`convert`.


        :param stream: Open binary file holding the book.
        :param options: Conversion options.
        :param file_ext: Extension of the book, without a dot.
        :param log: Conversion log.
        :param accelerators: Optional faster helpers offered by the host.
        :param output_dir: Folder to convert into. Everything already in it is deleted.
        :return: The result of :meth:`convert`.
        :raises PluginHostUnavailable: If the plugin has no host.
        """
        return self._require_runtime().conversion_InputFormatPlugin_call(
            self, stream, options, file_ext, log, accelerators, output_dir
        )

    def postprocess_book(
        self: _typing.Self, oeb: _typing.Any, opts: _typing.Any, log: _typing.Any
    ) -> None:
        """
        Adjust the book after it has been parsed, before the shared transforms run.

        The default does nothing.


        :param oeb: Parsed OEB book, changed in place.
        :param opts: Conversion options.
        :param log: Conversion log.
        :return: None.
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
        Adjust the parsed book for the format it is about to become.

        Use this when the input format holds something that only certain outputs can
        use. The default does nothing.


        :param oeb: Parsed OEB book, changed in place.
        :param opts: Conversion options.
        :param log: Conversion log.
        :param output_fmt: Extension of the output format.
        :return: None.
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
        Create the plugin's page in a graphical conversion dialog.

        No implementation is available: calibre's version was moved out of the plugin
        class, and its replacement is not part of this SDK.


        :param parent: Parent widget.
        :param get_option_by_name: Function returning the recommendation for an option
            name.
        :param get_option_help: Function returning the help text for an option name.
        :param db: Library database, used to load saved settings.
        :param book_id: Book being converted, or None for a batch or for defaults.
        :return: A widget, in a subclass that implements this.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError(
            "This is a interface problem. The code for this has been moved to LiuXin.interfaces.gui_common.customize"
        )


class OutputFormatPluginBase(Plugin):
    """
    Write an OEB book out as one ebook format.

    Subclasses set ``file_type`` and implement :meth:`convert`.


    :ivar oeb: The book being written. :meth:`convert` must assign this before
        :meth:`is_periodical` can be used.
    :ivar file_type: Extension this plugin writes, lower case and without a dot.
    :ivar common_options: Options shared by every output plugin. Do not override.
    :ivar options: This plugin's own options, as :class:`OptionRecommendation` objects.
    :ivar recommendations: Values this plugin suggests for options that belong to other
        parts of the conversion, as ``(name, value, level)`` tuples.
    """

    oeb: Any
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
        Describe the plugin by the format it writes.


        :return: Text such as ``"Convert ebooks to the epub format"``.
        """
        return _("Convert ebooks to the %s format") % self.file_type

    def __init__(self: _typing.Self, *args: _typing.Any) -> None:
        """
        Create the plugin with a progress reporter that ignores reports.


        :param args: The plugin's ZIP path, or None, as for ``PluginBase``.
        :return: None.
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
        Write the book to a file.

        Subclasses must override this.


        :param oeb_book: Parsed OEB book to write.
        :param output: Path to write to, or an open binary file. Leave a file that was
            passed in open.
        :param input_plugin: Input plugin that read the source, for outputs that depend
            on it.
        :param opts: Conversion options as attributes.
        :param log: Conversion log.
        :return: None.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError

    @property
    def is_periodical(self: _typing.Self) -> bool:
        """
        Return whether the book in ``self.oeb`` is a newspaper or magazine.


        :return: A true value if the first publication type starts with ``periodical:``.
            Without a publication type the result is that empty value, which is false
            but not necessarily ``False``.
        :raises AttributeError: If ``self.oeb`` has not been set.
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
        Adjust the styles of one HTML file while CSS is being flattened.

        The default does nothing.


        :param log: Conversion log.
        :param opts: Conversion options.
        :param item: Manifest item for the HTML file.
        :param stylizer: Object that resolves the item's styles.
        :return: None.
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
        Create the plugin's page in a graphical conversion dialog.

        No implementation is available;
        see :meth:`InputFormatPluginBase.gui_configuration_widget`.


        :param parent: Parent widget.
        :param get_option_by_name: Function returning the recommendation for an option
            name.
        :param get_option_help: Function returning the help text for an option name.
        :param db: Library database, used to load saved settings.
        :param book_id: Book being converted, or None for a batch or for defaults.
        :return: A widget, in a subclass that implements this.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError(
            "Method logic has been moved to LiuXin.interface.gui_common.customize"
        )
