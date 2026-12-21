"""
Provide base classes for conversion profiles.

A profile describes a device or reader: its screen, resolution and font sizes. An input
profile says what the source was designed for; an output profile says what the result
should suit. The conversion uses the two to scale fonts, margins and images.
"""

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
    Work out page and font measurements from a device description.

    Subclasses set the class attributes. Each instance then provides the values derived
    from them: ``width`` and ``height`` in pixels, ``width_pts`` and ``height_pts`` in
    points, ``fkey`` (the plain size list), and the lookups ``fnames`` and ``fnums``.

    ``FONT_SIZES`` names eight sizes, from ``xx-small`` up to HTML size 7, and they are
    paired with ``fsizes`` in order. A ninth size, as in the default list, has no name
    but stays in ``fkey``.


    :ivar fbase: Normal text size in points.
    :ivar fsizes: Font sizes in points, smallest first. On an instance this becomes a
        list of ``(CSS name, HTML size number, points)`` tuples.
    :ivar screen_size: Usable screen width and height in pixels.
    :ivar dpi: Screen resolution in dots per inch.
    """

    fbase = 12
    fsizes = [5, 7, 9, 12, 13.5, 17, 20, 22, 24]
    screen_size = (1600, 1200)
    dpi = 100

    def __init__(self: _typing.Self, *args: _typing.Any, **kwargs: _typing.Any) -> None:
        """
        Compute the measurements for this profile.


        :param args: Passed to ``PluginBase``: the plugin's ZIP path, or None.
        :param kwargs: Passed to ``PluginBase``.
        :return: None.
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
    """
    Return the text unchanged, marking it as text a host may translate.


    :param value: Text to mark.
    :return: The same text.
    """
    return value


class OutputProfileBase(IOProfilePluginBase):
    """
    Describe the device or reader a converted book is meant for.

    The defaults suit reading on a computer or on an unknown device.


    :ivar short_name: Name used to select the profile in options.
    :ivar comic_screen_size: Pixel size to which comic pages are scaled.
    :ivar supports_mobi_indexing: Whether the device can use a MOBI index for
        periodicals.
    :ivar touchscreen: Whether the device has a touch screen, which changes the layout
        of news downloads.
    :ivar touchscreen_news_css: Extra CSS for news on touch screens.
    :ivar extra_css_modules: Additional CSS modules the CSS parser should accept.
    :ivar periodical_date_in_title: Whether to put the date in a periodical's title.
    :ivar ratings_char: Character that draws one star of a rating.
    :ivar empty_ratings_char: Character that draws a missing star.
    :ivar unsupported_unicode_chars: Characters the device cannot show; they are
        replaced with ASCII.
    :ivar mobi_ems_per_blockquote: Left margin, in ems, that one MOBI ``blockquote``
        represents.
    :ivar epub_periodical_format: Special periodical format for EPUB, or None.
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
    Describe the device or program a source book was designed for.

    The defaults are for a book about which nothing is known.


    :ivar short_name: Name used to select the profile in options.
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
