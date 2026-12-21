"""
Provide the base class for plugins that look books up on the web.

:class:`SourceBase` holds what calibre-style metadata sources share: options, a browser,
small in-memory caches, and helpers that turn titles and authors into search terms.
"""

from __future__ import annotations

from LiuXin_alpha_plugins.api.metadata_sources import (
    LegacySourceOption as LegacySourceOption,
)

__stability__ = "experimental"
__license__ = "GPL-3.0-only"
__copyright__ = "Kovid Goyal and calibre contributors; extracted via LiuXin-alpha"
import logging
import os
import re
import threading

from LiuXin_alpha_plugins.application import PluginBase as Plugin
from LiuXin_alpha_plugins.application import _translate as _


def _env_truthy(name: str, default: bool = False) -> bool:
    """
    Read an on/off setting from an environment variable.


    :param name: Environment variable.
    :param default: Result when the variable is not set.
    :return: True for ``1``, ``true``, ``yes`` or ``on`` in any case, False for any
        other value.
    """
    raw = os.environ.get(name)
    if raw is None:
        return bool(default)
    return raw.strip().lower() in {"1", "true", "yes", "on"}


default_log = logging.getLogger(__name__)


class SourceBase(Plugin):
    """
    Look up metadata and covers for books on one website or service.

    Subclasses declare ``capabilities`` and implement the matching
    methods: :meth:`identify` to find metadata, :meth:`download_cover` to fetch covers.
    Results go into a queue as they arrive, not in the return value. A host is needed
    from the start, because construction loads the source's preferences.


    :ivar capabilities: What the source can do: ``"identify"``, ``"cover"``, or both.
    :ivar touched_fields: Metadata fields that :meth:`identify` may fill in, with
        identifiers written as ``"identifier:isbn"``.
    :ivar has_html_comments: Whether descriptions are returned as HTML.
    :ivar supports_gzip_transfer_encoding: Whether to accept compressed responses.
    :ivar ignore_ssl_errors: Skip certificate checks for this source. This allows its
        traffic to be tampered with.
    :ivar cached_cover_url_is_reliable: Whether a cached cover URL is known to lead to a
        cover.
    :ivar options: Settings for users to change, each with a ``name`` and ``default``.
    :ivar config_help_message: Text shown above the settings, or None.
    :ivar can_get_multiple_covers: Whether the source can return several covers for a
        book.
    :ivar auto_trim_covers: Whether borders should be trimmed from its covers.
    :ivar prefer_results_with_isbn: Whether to rank results that have an ISBN above
        others from this source.
    """

    type = _("Metadata source")
    author = "Kovid Goyal"
    supported_platforms = ["windows", "osx", "linux"]
    legacy_preference_component = "metadata_sources"
    capabilities = frozenset()
    touched_fields = frozenset()
    has_html_comments = False
    supports_gzip_transfer_encoding = False
    ignore_ssl_errors = False
    cached_cover_url_is_reliable = True
    options = ()
    config_help_message = None
    can_get_multiple_covers = False
    auto_trim_covers = False
    prefer_results_with_isbn = True

    def __init__(self, *args, **kwargs):
        """
        Create the source with empty caches and load its preferences.

        Every option's default is added to the preferences, along with an empty
        ``ignore_fields`` list.


        :param args: The first argument is the plugin's ZIP path; the rest are ignored.
        :param kwargs: ``plugin_path`` may be given by name; the rest are ignored.
        :return: None.
        :raises PluginHostUnavailable: If created without a host.
        """
        plugin_path = kwargs.get("plugin_path", None)
        if plugin_path is None and args:
            plugin_path = args[0]
        Plugin.__init__(self, plugin_path=plugin_path)
        self.running_a_test = False
        self._isbn_to_identifier_cache: dict[str, str] = {}
        self._identifier_to_cover_url_cache: dict[str, str] = {}
        self.cache_lock = threading.RLock()
        self._config_obj = None
        self._browser = None
        self.prefs = self.get_prefs()
        self.prefs.defaults.setdefault("ignore_fields", [])
        for opt in self.options:
            self.prefs.defaults.setdefault(opt.name, opt.default)

    def is_configured(self):
        """
        Return whether the source has all it needs to run.

        Override this if the source needs an account or key.


        :return: True by default.
        """
        return True

    def is_customizable(self):
        """
        Return whether the source has settings.


        :return: Always True, even for a source without options.
        """
        return True

    def customization_help(self, gui: bool = False):
        """
        Say that settings are changed in the graphical interface.


        :param gui: Ignored.
        :return: A fixed message.
        """
        return "This plugin can only be customized using the GUI"

    def config_widget(self):
        """
        Refuse to create a settings widget, because none has been ported.


        :return: Never returns.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError(
            "GUI config widgets for metadata sources are not ported in this environment."
        )

    def save_settings(self, config_widget):
        """
        Save a settings widget by calling its ``commit`` method, if it has one.


        :param config_widget: Widget to save.
        :return: None.
        """
        if hasattr(config_widget, "commit"):
            config_widget.commit()

    def get_prefs(self):
        """
        Return this source's preferences.


        :return: Dictionary-like object with a ``defaults`` mapping.
        :raises PluginHostUnavailable: If the source has no host.
        """
        return self._require_runtime().metadata_sources_Source_get_prefs(self)

    def user_agent(self):
        """
        Return the ``User-Agent`` header to send.


        :return: Header value chosen by the host.
        :raises PluginHostUnavailable: If the source has no host.
        """
        return self._require_runtime().metadata_sources_Source_user_agent(self)

    def _rotate_user_agents(self) -> bool:
        """
        Return whether each browser should get a new ``User-Agent``.


        :return: The ``LIUXIN_WEB_SOURCES_RANDOM_UA`` setting; off by default.
        """
        return _env_truthy("LIUXIN_WEB_SOURCES_RANDOM_UA", default=False)

    def _use_rich_headers(self) -> bool:
        """
        Return whether to send the fuller set of headers a desktop browser would.


        :return: The ``LIUXIN_WEB_SOURCES_RICH_HEADERS`` setting; on by default.
        """
        return _env_truthy("LIUXIN_WEB_SOURCES_RICH_HEADERS", default=True)

    def _create_browser(self):
        """
        Ask the host for a browser configured for this source.


        :return: New browser.
        :raises PluginHostUnavailable: If the source has no host.
        """
        return self._require_runtime().metadata_sources_Source_create_browser(self)

    def browser(self):
        """
        Return a browser for one task or thread.

        Normally this is a clone of a browser that the source keeps. When ``User-Agent``
        rotation is on, a new one is created each time.


        :return: Browser that the caller can use without affecting others.
        """
        if self._rotate_user_agents():
            return self._create_browser()
        if self._browser is None:
            self._browser = self._create_browser()
        return self._browser.clone_browser()

    def get_related_isbns(self, id_):
        r"""
        Find the cached ISBNs that led to one of this source's identifiers.

        The cache lock is held while the results are being iterated, so finish with the
        iterator promptly.


        :param id\_: This source's identifier for a book.
        :return: Iterator over the ISBNs.
        """
        with self.cache_lock:
            for isbn, query in self._isbn_to_identifier_cache.items():
                if query == id_:
                    yield isbn

    def cache_isbn_to_identifier(self, isbn, identifier):
        """
        Remember which of this source's identifiers an ISBN belongs to.


        :param isbn: ISBN.
        :param identifier: This source's identifier for the book.
        :return: None.
        """
        with self.cache_lock:
            self._isbn_to_identifier_cache[isbn] = identifier

    def cached_isbn_to_identifier(self, isbn):
        """
        Look up an ISBN remembered earlier, without using the network.


        :param isbn: ISBN.
        :return: This source's identifier, or None if it is not cached.
        """
        with self.cache_lock:
            return self._isbn_to_identifier_cache.get(isbn, None)

    def cache_identifier_to_cover_url(self, id_, url):
        r"""
        Remember where a book's cover is.


        :param id\_: This source's identifier for the book.
        :param url: Address of the cover.
        :return: None.
        """
        with self.cache_lock:
            self._identifier_to_cover_url_cache[id_] = url

    def cached_identifier_to_cover_url(self, id_):
        r"""
        Look up a cover address remembered earlier, without using the network.


        :param id\_: This source's identifier for the book.
        :return: Address of the cover, or None if it is not cached.
        """
        with self.cache_lock:
            return self._identifier_to_cover_url_cache.get(id_, None)

    def dump_caches(self):
        """
        Copy both caches, so they can be handed to another process.


        :return: Dictionary with ``isbn_to_identifier`` and ``identifier_to_cover``
            mappings.
        """
        with self.cache_lock:
            return {
                "isbn_to_identifier": self._isbn_to_identifier_cache.copy(),
                "identifier_to_cover": self._identifier_to_cover_url_cache.copy(),
            }

    def load_caches(self, dump):
        """
        Add entries from :meth:`dump_caches` to this source's caches.

        Existing entries stay unless the dump has the same key.


        :param dump: Dictionary returned by :meth:`dump_caches`; missing parts are
            ignored.
        :return: None.
        """
        with self.cache_lock:
            self._isbn_to_identifier_cache.update(dump.get("isbn_to_identifier", {}))
            self._identifier_to_cover_url_cache.update(
                dump.get("identifier_to_cover", {})
            )

    def get_author_tokens(self, authors, only_first_author=True):
        """
        Split author names into words suitable for a search.

        Punctuation is removed, and words of one or two letters, "von", "van" and
        "Unknown" are left out. In a name containing a comma, the first word moves to
        the end, so ``"Asimov, Isaac"`` gives ``Isaac`` then ``Asimov``.


        :param authors: Author names, or None.
        :param only_first_author: Use only the first author.
        :return: Iterator over the words, in their original case.
        """
        if not authors:
            return
        remove_pat = re.compile('[!@#$%^&*()（）「」{}`~"\\s\\[\\]/]')
        replace_pat = re.compile("[-+.:;,，。；：]")
        selected = authors[:1] if only_first_author else authors
        for author in selected:
            has_comma = "," in author
            author = replace_pat.sub(" ", author)
            parts = author.split()
            if has_comma:
                parts = parts[1:] + parts[:1]
            for tok in parts:
                tok = remove_pat.sub("", tok).strip()
                if len(tok) > 2 and tok.lower() not in (
                    "von",
                    "van",
                    _("Unknown").lower(),
                ):
                    yield tok

    def get_title_tokens(self, title, strip_joiners=True, strip_subtitle=False):
        """
        Split a title into words suitable for a search.

        Edition notes in brackets, such as ``(2nd edition)`` or ``[Paperback]``, are
        removed along with punctuation, and ``1,000`` becomes ``1000``.


        :param title: Title, or None.
        :param strip_joiners: Leave out "a", "and", "the" and "&".
        :param strip_subtitle: Also remove bracketed text and anything after a colon or
            slash, unless almost nothing would be left.
        :return: Iterator over the words, in their original case.
        """
        if not title:
            return
        if strip_subtitle:
            subtitle = re.compile("([\\(\\[\\{].*?[\\)\\]\\}]|[/:\\\\].*$)")
            stripped = subtitle.sub("", title)
            if len(stripped) > 1:
                title = stripped
        patterns = [
            (
                re.compile(
                    "(?i)[({\\[](\\d{4}|omnibus|anthology|hardcover|audiobook|audio\\scd|paperback|turtleback|mass\\s*market|edition|ed\\.)[\\])}]"
                ),
                "",
            ),
            (re.compile("(?i)[({\\[].*?(edition|ed.).*?[\\]})]"), ""),
            (re.compile("(\\d+),(\\d+)"), "\\1\\2"),
            (re.compile("(\\s-)"), " "),
            (re.compile("'(?!s)"), ""),
            (re.compile('[:,;!@$%^&*(){}.`~"\\s\\[\\]/]'), " "),
        ]
        for pat, repl in patterns:
            title = pat.sub(repl, title)
        for token in title.split():
            token = token.strip()
            if token and (
                not strip_joiners or token.lower() not in ("a", "and", "the", "&")
            ):
                yield token

    def split_jobs(self, jobs, num):
        """
        Share work out evenly among a number of groups.

        Jobs are dealt out in turn, starting from the last, so the original order is not
        kept.


        :param jobs: Work items.
        :param num: Number of groups wanted; anything below 1 counts as 1.
        :return: Lists of jobs. Empty groups are left out, so there may be fewer than
            ``num``.
        """
        groups = [[] for _ in range(max(1, int(num)))]
        pending = list(jobs)
        while pending:
            for group in groups:
                if not pending:
                    break
                group.append(pending.pop())
        return [group for group in groups if group]

    def test_fields(self, mi):
        """
        Find a field this source promises to fill but left empty on a result.

        This is a check for testing a source, using ``touched_fields``.


        :param mi: Metadata returned by the source.
        :return: Name of one missing field, or None if every field is present. When
            several are missing, which one is returned is arbitrary.
        """
        for key in self.touched_fields:
            if key.startswith("identifier:"):
                ident_key = key.partition(":")[-1]
                if not getattr(mi, "has_identifier", lambda x: False)(ident_key):
                    return "identifier: " + ident_key
            elif getattr(mi, "is_null", lambda x: True)(key):
                return key
        return None

    def clean_downloaded_metadata(self, mi):
        """
        Tidy a result by calling its ``clean`` method, for English or unknown languages.

        Other languages are left alone, because the tidying uses English capitalization.
        Objects without a ``clean`` method are also left alone.


        :param mi: Metadata to tidy in place.
        :return: None.
        """
        docase = getattr(mi, "language", None) == "eng" or getattr(
            mi, "is_null", lambda x: False
        )("language")
        if docase and hasattr(mi, "clean"):
            mi.clean()

    def download_multiple_covers(
        self,
        title,
        authors,
        urls,
        get_best_cover,
        timeout,
        result_queue,
        abort,
        log,
        prefs_name="max_covers",
    ):
        """
        Download several covers at once, with one thread each.

        This returns when every download has finished, the time is up or ``abort`` is
        set. Threads still running then are left to finish in the background and may
        still add covers to the queue.


        :param title: Title of the book, used only in the log.
        :param authors: Authors of the book, used only in the log.
        :param urls: Addresses of the covers, best first.
        :param get_best_cover: Download only the first.
        :param timeout: Seconds to wait overall, and also the limit for each request.
        :param result_queue: Queue that receives ``(source, image bytes)`` pairs.
        :param abort: Event that stops the wait when set.
        :param log: Log function.
        :param prefs_name: Preference holding the maximum number of covers; None or
            empty for no maximum.
        :return: None.
        """
        if not urls:
            log(f"No images found for title={title!r} authors={authors!r}")
            return
        import time
        from threading import Thread

        max_covers = self.prefs.get(prefs_name, len(urls)) if prefs_name else len(urls)
        urls = list(urls)[: max(1, int(max_covers))]
        if get_best_cover:
            urls = urls[:1]
        log(f"Downloading {len(urls)} covers")
        workers = [
            Thread(
                target=self.download_image,
                args=(u, timeout, log, result_queue),
                daemon=True,
            )
            for u in urls
        ]
        for worker in workers:
            worker.start()
        start = time.time()
        while time.time() - start < timeout and (not abort.is_set()):
            if not any((w.is_alive() for w in workers)):
                break
            abort.wait(0.1)

    def download_image(self, url, timeout, log, result_queue):
        """
        Download one cover and put it in the queue.

        Any failure is logged and otherwise ignored, so an address without a result
        simply adds nothing. The data is not checked to be an image.


        :param url: Address of the cover.
        :param timeout: Seconds to allow for the request.
        :param log: Log function.
        :param result_queue: Queue that receives a ``(source, image bytes)`` pair.
        :return: None.
        """
        try:
            payload = self.browser().open_novisit(url, timeout=timeout).read()
            result_queue.put((self, payload))
            log(f"Downloaded cover from: {url}")
        except Exception as err:
            self._require_runtime().source_log_exception(
                "Failed to download cover.",
                err,
                "DEBUG",
                ("url", url),
                ("plugin", self.name),
            )

    def get_book_url(self, identifiers):
        """
        Return a link to the book's page on this source.

        The default has no links.


        :param identifiers: The book's identifiers, keyed by type.
        :return: An ``(identifier type, identifier, URL)`` tuple, or None if the source
            does not recognize any of them.
        """
        return None

    def get_book_url_name(self, idtype, idval, url):
        """
        Return the text to show for a link from :meth:`get_book_url`.


        :param idtype: Identifier type.
        :param idval: Identifier.
        :param url: Address of the page.
        :return: The source's name by default.
        """
        return self.name

    def get_book_urls(self, identifiers):
        """
        Return every link to the book on this source.

        Override this for a source that can offer several; the default
        wraps :meth:`get_book_url`.


        :param identifiers: The book's identifiers, keyed by type.
        :return: Sequence of ``(identifier type, identifier, URL)`` tuples, possibly
            empty.
        """
        data = self.get_book_url(identifiers)
        if data is None:
            return ()
        return (data,)

    def get_cached_cover_url(self, identifiers):
        """
        Return the address of the book's cover, using only cached information.


        :param identifiers: The book's identifiers, keyed by type.
        :return: Address of the cover, or None. The default is always None; sources with
            covers should override it.
        """
        return None

    def id_from_url(self, url):
        """
        Recognize a link to a book on this source.


        :param url: Address to examine.
        :return: An ``(identifier type, identifier)`` tuple, or None if it is not one of
            this source's pages. The default is always None.
        """
        return None

    def identify_results_keygen(self, title=None, authors=None, identifiers={}):
        """
        Return a sort key that puts this source's best results first.


        :param title: Title searched for.
        :param authors: Author names searched for.
        :param identifiers: Identifiers searched for.
        :return: Function taking a metadata result and returning its sort key.
        :raises PluginHostUnavailable: If the source has no host.
        """
        return self._require_runtime().metadata_sources_Source_identify_results_keygen(
            self, title, authors, identifiers
        )

    def identify(
        self,
        log,
        result_queue,
        abort,
        title=None,
        authors=None,
        identifiers={},
        timeout=30,
    ):
        """
        Search for a book and queue the metadata found.

        The default finds nothing. An implementation should put each result in
        ``result_queue`` as soon as it has it, stop early once ``abort`` is set, and use
        whichever search details were given.


        :param log: Log for messages and errors.
        :param result_queue: Queue that receives metadata objects.
        :param abort: Event that is set when the search should stop.
        :param title: Title, if known.
        :param authors: Author names, if known.
        :param identifiers: Identifiers keyed by type. Do not modify this; the default
            is a shared dictionary.
        :param timeout: Seconds to allow for each network request.
        :return: None on success, or a message describing the failure.
        """
        return None

    def download_cover(
        self,
        log,
        result_queue,
        abort,
        title=None,
        authors=None,
        identifiers={},
        timeout=30,
        get_best_cover=False,
    ):
        """
        Find a book's cover and queue the image.

        The default finds nothing. An implementation should
        try :meth:`get_cached_cover_url` first and otherwise run :meth:`identify`.


        :param log: Log for messages and errors.
        :param result_queue: Queue that receives ``(source, image bytes)`` pairs.
        :param abort: Event that is set when the download should stop.
        :param title: Title, if known.
        :param authors: Author names, if known.
        :param identifiers: Identifiers keyed by type. Do not modify this; the default
            is a shared dictionary.
        :param timeout: Seconds to allow for each network request.
        :param get_best_cover: Return only the best cover when the source has several.
        :return: None.
        """
        return None
