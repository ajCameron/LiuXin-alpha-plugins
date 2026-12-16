"""Shared font and screen calculations for conversion profile authors."""

from __future__ import annotations

__stability__ = "experimental"
__license__ = "GPL-3.0-only"
__copyright__ = "Kovid Goyal and calibre contributors; extracted via LiuXin-alpha"
import typing as _typing

from LiuXin_alpha_plugins.application import PluginBase as BasePlugin

izip = zip
FONT_SIZES = [
    ("xx-small", 1),
    ("x-small", None),
    ("small", 2),
    ("medium", 3),
    ("large", 4),
    ("x-large", 5),
    ("xx-large", 6),
    (None, 7),
]


class IOProfilePluginBase(BasePlugin):
    """
    Base plugin for all file format Inputs and Outputs.

    Example:
        Exercise IOProfilePluginBase through a consuming regression::

            python -m pytest -q tests/plugins/test_plugin_base.py
    """

    fbase = 12
    fsizes = [5, 7, 9, 12, 13.5, 17, 20, 22, 24]
    screen_size = (1600, 1200)
    dpi = 100

    def __init__(self: _typing.Self, *args: _typing.Any, **kwargs: _typing.Any) -> None:
        """
        Initialize and validate the ioprofilepluginbase state.

        Example:
            Exercise IOProfilePluginBase.  init   through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param args: Positional values forwarded to the compatibility implementation.
        :param kwargs: Keyword values forwarded to the compatibility implementation.
        :return: None; validated state is stored on the receiving object.
        """
        BasePlugin.__init__(self, *args, **kwargs)
        self.width, self.height = self.screen_size
        fsizes = list(self.fsizes)
        self.fkey = list(self.fsizes)
        self.fsizes = []
        for (name, num), size in izip(FONT_SIZES, fsizes):
            self.fsizes.append((name, num, float(size)))
        self.fnames = dict(((name, sz) for name, _, sz in self.fsizes if name))
        self.fnums = dict(((num, sz) for _, num, sz in self.fsizes if num))
        self.width_pts = self.width * 72.0 / self.dpi
        self.height_pts = self.height * 72.0 / self.dpi


def _(value: str) -> str:
    return value


class OutputProfileBase(IOProfilePluginBase):
    """
    Output Profiles are for when you're producing documents for a specific device.

    Example:
        Exercise OutputProfile through a consuming regression::

            python -m pytest -q tests/plugins/test_plugin_base.py
    """

    author = "Kovid Goyal"
    supported_platforms = {"windows", "osx", "linux"}
    can_be_disabled = False
    type = _("Output profile")
    name = "Default Output Profile"
    short_name = "default"
    description = _(
        "This profile tries to provide sane defaults and is useful if you want to produce a document intended to be read at a computer or on a range of devices."
    )
    comic_screen_size = (584, 754)
    supports_mobi_indexing = False
    touchscreen = False
    touchscreen_news_css = ""
    extra_css_modules = []
    periodical_date_in_title = True
    ratings_char = "*"
    empty_ratings_char = " "
    unsupported_unicode_chars = []
    mobi_ems_per_blockquote = 1.0
    epub_periodical_format = None


class InputProfileBase(IOProfilePluginBase):
    """
    Default options for Input Profiles - used when converting ebooks to OEB as part of the conversion pipeline.

    Example:
        Exercise InputProfile through a consuming regression::

            python -m pytest -q tests/plugins/test_plugin_base.py
    """

    author = "Kovid Goyal"
    supported_platforms = {"windows", "osx", "linux"}
    can_be_disabled = False
    type = _("Input profile")
    name = "Default Input Profile"
    short_name = "default"
    description = _(
        "This profile tries to provide sane defaults and is useful if you know nothing about the input document."
    )
