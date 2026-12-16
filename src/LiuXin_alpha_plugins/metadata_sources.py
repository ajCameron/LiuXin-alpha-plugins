"""Shared native metadata-source declarations, caches and token helpers."""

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
    raw = os.environ.get(name)
    if raw is None:
        return bool(default)
    return raw.strip().lower() in {"1", "true", "yes", "on"}


default_log = logging.getLogger(__name__)


class SourceBase(Plugin):
    """
    Define shared configuration, browser, cache, token and result contracts for metadata plugins.

    Example:
        Exercise Source with the owning regression module::

            python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py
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
        Initialize base state while preserving shared source configuration and caches.

        Example:
            Exercise Source.  init   with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param args: Positional command-line or initializer arguments.
        :param kwargs: Keyword arguments forwarded to the shared implementation.
        :return: None.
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
        Perform the base is configured operation with explicit ordering and failure behavior.

        Example:
            Exercise Source.is configured with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :return: True when the described condition is satisfied; otherwise False.
        """
        return True

    def is_customizable(self):
        """
        Perform the base is customizable operation with explicit ordering and failure behavior.

        Example:
            Exercise Source.is customizable with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :return: True when the described condition is satisfied; otherwise False.
        """
        return True

    def customization_help(self, gui: bool = False):
        """
        Perform the base customization help operation with explicit ordering and failure behavior.

        Example:
            Exercise Source.customization help with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :return: The normalized provider value, metadata result or collection described
            above.
        """
        return "This plugin can only be customized using the GUI"

    def config_widget(self):
        """
        Perform the base config widget operation with explicit ordering and failure behavior.

        Example:
            Exercise Source.config widget with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :return: The normalized provider value, metadata result or collection described
            above.
        """
        raise NotImplementedError(
            "GUI config widgets for metadata sources are not ported in this environment."
        )

    def save_settings(self, config_widget):
        """
        Perform the base save settings operation with explicit ordering and failure behavior.

        Example:
            Exercise Source.save settings with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param config_widget: Configuration widget whose values should be persisted.
        :return: None.
        """
        if hasattr(config_widget, "commit"):
            config_widget.commit()

    def get_prefs(self):
        """
        Return prefs under this provider's cache and fallback policy.

        Example:
            Exercise Source.get prefs with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :return: The normalized provider value, metadata result or collection described
            above.
        """
        return self._require_runtime().metadata_sources_Source_get_prefs(self)

    def user_agent(self):
        """
        Perform the base user agent operation with explicit ordering and failure behavior.

        Example:
            Exercise Source.user agent with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :return: The normalized provider value, metadata result or collection described
            above.
        """
        return self._require_runtime().metadata_sources_Source_user_agent(self)

    def _rotate_user_agents(self) -> bool:
        """
        Perform the base rotate user agents operation with explicit ordering and failure behavior.

        Example:
            Exercise Source. rotate user agents with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :return: The normalized provider value, metadata result or collection described
            above.
        """
        return _env_truthy("LIUXIN_WEB_SOURCES_RANDOM_UA", default=False)

    def _use_rich_headers(self) -> bool:
        """
        Perform the base use rich headers operation with explicit ordering and failure behavior.

        Example:
            Exercise Source. use rich headers with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :return: The normalized provider value, metadata result or collection described
            above.
        """
        return _env_truthy("LIUXIN_WEB_SOURCES_RICH_HEADERS", default=True)

    def _create_browser(self):
        """
        Perform the base create browser operation with explicit ordering and failure behavior.

        Example:
            Exercise Source. create browser with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :return: The normalized provider value, metadata result or collection described
            above.
        """
        return self._require_runtime().metadata_sources_Source_create_browser(self)

    def browser(self):
        """
        Create the standard-library browser adapter used by dependency-light source plugins.

        Example:
            Exercise Source.browser with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :return: The normalized provider value, metadata result or collection described
            above.
        """
        if self._rotate_user_agents():
            return self._create_browser()
        if self._browser is None:
            self._browser = self._create_browser()
        return self._browser.clone_browser()

    def get_related_isbns(self, id_):
        """
        Return related isbns under this provider's cache and fallback policy.

        Example:
            Exercise Source.get related isbns with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param id\\_: Provider identifier used for cache lookup or storage.
        :return: The normalized provider value, metadata result or collection described
            above.
        """
        with self.cache_lock:
            for isbn, query in self._isbn_to_identifier_cache.items():
                if query == id_:
                    yield isbn

    def cache_isbn_to_identifier(self, isbn, identifier):
        """
        Update cache isbn to identifier while keeping related identifier and cover mappings coherent.

        Example:
            Exercise Source.cache isbn to identifier with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param isbn: ISBN value used for direct lookup or related-edition resolution.
        :param identifier: Provider identifier associated with an ISBN cache entry.
        :return: None.
        """
        with self.cache_lock:
            self._isbn_to_identifier_cache[isbn] = identifier

    def cached_isbn_to_identifier(self, isbn):
        """
        Return cached isbn to identifier when present without network access.

        Example:
            Exercise Source.cached isbn to identifier with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param isbn: ISBN value used for direct lookup or related-edition resolution.
        :return: The normalized provider value, metadata result or collection described
            above.
        """
        with self.cache_lock:
            return self._isbn_to_identifier_cache.get(isbn, None)

    def cache_identifier_to_cover_url(self, id_, url):
        """
        Update cache identifier to cover url while keeping related identifier and cover mappings coherent.

        Example:
            Exercise Source.cache identifier to cover url with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param id\\_: Provider identifier used for cache lookup or storage.
        :param url: Provider URL to normalize, request or associate with cached data.
        :return: None.
        """
        with self.cache_lock:
            self._identifier_to_cover_url_cache[id_] = url

    def cached_identifier_to_cover_url(self, id_):
        """
        Return cached identifier to cover url when present without network access.

        Example:
            Exercise Source.cached identifier to cover url with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param id\\_: Provider identifier used for cache lookup or storage.
        :return: The normalized provider value, metadata result or collection described
            above.
        """
        with self.cache_lock:
            return self._identifier_to_cover_url_cache.get(id_, None)

    def dump_caches(self):
        """
        Serialize shared source caches for transfer or persistence.

        Example:
            Exercise Source.dump caches with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :return: The normalized provider value, metadata result or collection described
            above.
        """
        with self.cache_lock:
            return {
                "isbn_to_identifier": self._isbn_to_identifier_cache.copy(),
                "identifier_to_cover": self._identifier_to_cover_url_cache.copy(),
            }

    def load_caches(self, dump):
        """
        Restore shared source caches from a prior serialized dump.

        Example:
            Exercise Source.load caches with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param dump: Serialized source-cache state to restore.
        :return: None.
        """
        with self.cache_lock:
            self._isbn_to_identifier_cache.update(dump.get("isbn_to_identifier", {}))
            self._identifier_to_cover_url_cache.update(
                dump.get("identifier_to_cover", {})
            )

    def get_author_tokens(self, authors, only_first_author=True):
        """
        Return normalized author search tokens, optionally restricting lookup to the first author.

        Example:
            Exercise Source.get author tokens with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param authors: Author names used to construct or rank the provider query.
        :param only_first_author: Value supplied for only first author.
        :return: The normalized provider value, metadata result or collection described
            above.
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
        Return normalized title search tokens with configurable joiner and subtitle stripping.

        Example:
            Exercise Source.get title tokens with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param title: Book title used to construct or rank the provider query.
        :param strip_joiners: Value supplied for strip joiners.
        :param strip_subtitle: Value supplied for strip subtitle.
        :return: The normalized provider value, metadata result or collection described
            above.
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
        Partition work items into a bounded number of balanced job lists.

        Example:
            Exercise Source.split jobs with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param jobs: Work items to partition into balanced job groups.
        :param num: Maximum number of groups or results requested.
        :return: The normalized provider value, metadata result or collection described
            above.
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
        Return touched metadata fields that are absent or unusable on a result.

        Example:
            Exercise Source.test fields with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param mi: Metadata object supplying identifiers or receiving normalized fields.
        :return: The normalized provider value, metadata result or collection described
            above.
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
        Perform the base clean downloaded metadata operation with explicit ordering and failure behavior.

        Example:
            Exercise Source.clean downloaded metadata with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param mi: Metadata object supplying identifiers or receiving normalized fields.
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
        Perform the base download multiple covers operation with explicit ordering and failure behavior.

        Example:
            Exercise Source.download multiple covers with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param title: Book title used to construct or rank the provider query.
        :param authors: Author names used to construct or rank the provider query.
        :param urls: Ordered cover or provider URLs to process.
        :param get_best_cover: Stop after the best usable cover when true.
        :param timeout: Maximum duration in seconds for the network or worker operation.
        :param result_queue: Queue receiving normalized metadata or cover results.
        :param abort: Event-like cancellation signal checked before and during network work.
        :param log: Logger receiving structured provider diagnostics.
        :param prefs_name: Preference key controlling the cover-result limit.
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
        Resolve and download cover candidates, honor cancellation and enqueue valid image bytes.

        Example:
            Exercise Source.download image with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param url: Provider URL to normalize, request or associate with cached data.
        :param timeout: Maximum duration in seconds for the network or worker operation.
        :param log: Logger receiving structured provider diagnostics.
        :param result_queue: Queue receiving normalized metadata or cover results.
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
        Return canonical provider link tuples for recognized metadata identifiers.

        Example:
            Exercise Source.get book url with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param identifiers: Metadata identifier mapping used for direct lookup and cache
            resolution.
        :return: The normalized provider value, metadata result or collection described
            above.
        """
        return None

    def get_book_url_name(self, idtype, idval, url):
        """
        Return canonical provider link tuples for recognized metadata identifiers.

        Example:
            Exercise Source.get book url name with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param idtype: Provider identifier scheme displayed by a source link.
        :param idval: Provider identifier value displayed by a source link.
        :param url: Provider URL to normalize, request or associate with cached data.
        :return: The normalized provider value, metadata result or collection described
            above.
        """
        return self.name

    def get_book_urls(self, identifiers):
        """
        Return canonical provider link tuples for recognized metadata identifiers.

        Example:
            Exercise Source.get book urls with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param identifiers: Metadata identifier mapping used for direct lookup and cache
            resolution.
        :return: The normalized provider value, metadata result or collection described
            above.
        """
        data = self.get_book_url(identifiers)
        if data is None:
            return ()
        return (data,)

    def get_cached_cover_url(self, identifiers):
        """
        Return cached cover url when present without network access.

        Example:
            Exercise Source.get cached cover url with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param identifiers: Metadata identifier mapping used for direct lookup and cache
            resolution.
        :return: The normalized provider value, metadata result or collection described
            above.
        """
        return None

    def id_from_url(self, url):
        """
        Extract a normalized provider identifier from a recognized canonical URL.

        Example:
            Exercise Source.id from url with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param url: Provider URL to normalize, request or associate with cached data.
        :return: The normalized provider value, metadata result or collection described
            above.
        """
        return None

    def identify_results_keygen(self, title=None, authors=None, identifiers={}):
        """
        Build the stable comparison key used to rank one source's identify results.

        Example:
            Exercise Source.identify results keygen with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param title: Book title used to construct or rank the provider query.
        :param authors: Author names used to construct or rank the provider query.
        :param identifiers: Metadata identifier mapping used for direct lookup and cache
            resolution.
        :return: The normalized provider value, metadata result or collection described
            above.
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
        Run provider lookup, honor cancellation, isolate per-result failures and enqueue normalized metadata.

        Example:
            Exercise Source.identify with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param log: Logger receiving structured provider diagnostics.
        :param result_queue: Queue receiving normalized metadata or cover results.
        :param abort: Event-like cancellation signal checked before and during network work.
        :param title: Book title used to construct or rank the provider query.
        :param authors: Author names used to construct or rank the provider query.
        :param identifiers: Metadata identifier mapping used for direct lookup and cache
            resolution.
        :param timeout: Maximum duration in seconds for the network or worker operation.
        :return: None.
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
        Resolve and download cover candidates, honor cancellation and enqueue valid image bytes.

        Example:
            Exercise Source.download cover with the owning regression module::

                python -m pytest -q tests/metadata/web_sources/test_web_sources_base.py


        :param log: Logger receiving structured provider diagnostics.
        :param result_queue: Queue receiving normalized metadata or cover results.
        :param abort: Event-like cancellation signal checked before and during network work.
        :param title: Book title used to construct or rank the provider query.
        :param authors: Author names used to construct or rank the provider query.
        :param identifiers: Metadata identifier mapping used for direct lookup and cache
            resolution.
        :param timeout: Maximum duration in seconds for the network or worker operation.
        :param get_best_cover: Stop after the best usable cover when true.
        :return: None.
        """
        return None
