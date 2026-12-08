# Contracts adapted from calibre ebooks/metadata/sources/base.py via LiuXin-alpha.
# Copyright Kovid Goyal and calibre contributors. GPL-3.0-only.

"""Draft web metadata provider hooks, without networking, caches or browser creation."""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Protocol, Self


class Cancellation(Protocol):
    """
    Read a cooperative cancellation flag without owning its lifetime.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough web-metadata-sources``
        for a standalone demonstration; see docs/drafts/metadata_sources.md.
    """

    def is_set(self) -> bool:
        """
        Return whether the caller has requested cancellation.

        Checking is cooperative: a false value does not guarantee the next operation
        will complete before cancellation or timeout.


        :return: Whether the caller has requested cancellation.
        """
        ...


class ResultQueue[ResultT](Protocol):
    """
    Compatible with queue.Queue; producers must observe cancellation between puts.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough web-metadata-sources``
        for a standalone demonstration; see docs/drafts/metadata_sources.md.
    """

    def put(
        self, item: ResultT, block: bool = True, timeout: float | None = None
    ) -> None:
        """
        Enqueue item using queue.Queue-compatible blocking/timeout semantics.

        block=False must not wait. Observe cancellation between puts; a blocked put
        is not automatically interrupted by the separate cancellation object.


        :param item: Result to enqueue without transferring queue ownership.
        :param block: Whether to wait for queue capacity; false must not wait.
        :param timeout: Maximum queue wait in seconds, or ``None`` for an unbounded
            blocking wait.
        :return: ``None``.
        """
        ...


class SourceLog(Protocol):
    """
    Borrow the owning source host's logging operations.

    Implementations may adapt a logging.Logger; this port does not configure
    handlers or define a network/error retry policy.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough web-metadata-sources``
        for a standalone demonstration; see docs/drafts/metadata_sources.md.
    """

    def debug(self, msg: object, *args: object) -> None:
        """
        Emit a debug-level message through the borrowed host logger.

        msg and args follow the logger's formatting convention; avoid eager formatting
        when it is unnecessary.


        :param msg: Message object passed through the borrowed host logger.
        :param args: Arguments interpreted using the borrowed logger's formatting
            convention.
        :return: ``None``.
        """
        ...

    def info(self, msg: object, *args: object) -> None:
        """
        Emit a info-level message through the borrowed host logger.

        msg and args follow the logger's formatting convention; avoid eager formatting
        when it is unnecessary.


        :param msg: Message object passed through the borrowed host logger.
        :param args: Arguments interpreted using the borrowed logger's formatting
            convention.
        :return: ``None``.
        """
        ...

    def warning(self, msg: object, *args: object) -> None:
        """
        Emit a warning-level message through the borrowed host logger.

        msg and args follow the logger's formatting convention; avoid eager formatting
        when it is unnecessary.


        :param msg: Message object passed through the borrowed host logger.
        :param args: Arguments interpreted using the borrowed logger's formatting
            convention.
        :return: ``None``.
        """
        ...

    def error(self, msg: object, *args: object) -> None:
        """
        Emit a error-level message through the borrowed host logger.

        msg and args follow the logger's formatting convention; avoid eager formatting
        when it is unnecessary.


        :param msg: Message object passed through the borrowed host logger.
        :param args: Arguments interpreted using the borrowed logger's formatting
            convention.
        :return: ``None``.
        """
        ...

    def exception(self, msg: object, *args: object) -> None:
        """
        Emit a exception-level message through the borrowed host logger.

        msg and args follow the logger's formatting convention; avoid eager formatting
        when it is unnecessary. Call from an exception handler to retain traceback context.


        :param msg: Message object passed through the borrowed host logger.
        :param args: Arguments interpreted using the borrowed logger's formatting
            convention.
        :return: ``None``.
        """
        ...


@dataclass(frozen=True, slots=True)
class SourceOption:
    """
    Passive option description; validation and persistence belong to the host.

    No persistence or validation is performed.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough web-metadata-sources``
        for a standalone demonstration; see docs/drafts/metadata_sources.md.


    :ivar name: Setting identifier supplied to the source host.
    :ivar type: Host-defined setting value kind.
    :ivar default: Passive default requiring host validation.
    :ivar label: Human-readable setting label.
    :ivar desc: Human-readable setting description.
    :ivar choices: Allowed selectors mapped to labels, or ``None`` for no supplied
        choices.
    """

    name: str
    type: str
    default: object
    label: str
    desc: str
    choices: Mapping[str, str] | None = None


class MetadataSource[MetadataT, SortKeyT](Protocol):
    """
    Author entry points of Source, with safe None defaults for identifiers.

    identify queues metadata objects. download_cover queues (source, bytes), as
    the current host expects. No sentinel is queued; callback return means done.
    Queues, cancellation and logging are borrowed for the call. timeout is a
    per-call request, not an SDK-enforced deadline. Network failures propagate or
    are logged according to the owning host's policy.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough web-metadata-sources``
        for a standalone demonstration; see docs/drafts/metadata_sources.md.
    """

    @property
    def capabilities(self) -> frozenset[str]:
        """
        Return advertised source operations such as identify and cover.

        The owning host validates names and required hooks; advertising is not probing.


        :return: Advertised source operations such as identify and cover.
        """
        ...

    @property
    def touched_fields(self) -> frozenset[str]:
        """
        Return metadata field names this source may fill, including identifier keys.


        :return: Metadata field names this source may fill, including identifier keys.
        """
        ...

    def identify(
        self,
        log: SourceLog,
        result_queue: ResultQueue[MetadataT],
        abort: Cancellation,
        title: str | None = None,
        authors: Sequence[str] | None = None,
        identifiers: Mapping[str, str] | None = None,
        timeout: float = 30,
    ) -> None:
        """
        Queue matching MetadataT results for title, authors and identifiers.

        Treat identifiers=None as no identifiers. Borrow log, result_queue and abort;
        check abort between work units. timeout is a request, not an SDK-enforced
        deadline. Queue no completion sentinel; returning ends this producer call.


        :param log: Borrowed host logger for diagnostics and progress.
        :param result_queue: Borrowed result sink; do not enqueue a completion sentinel.
        :param abort: Borrowed cooperative cancellation flag to check between work
            units.
        :param title: Title hint, or ``None`` when no title is supplied.
        :param authors: Author-name hints, or ``None`` when no authors are supplied.
        :param identifiers: Identifier type/value hints; optional ``None`` means no
            hints.
        :param timeout: Requested operation timeout in seconds; the SDK enforces no
            deadline.
        :return: ``None``.
        """
        ...

    def download_cover(
        self,
        log: SourceLog,
        result_queue: ResultQueue[tuple[Self, bytes]],
        abort: Cancellation,
        title: str | None = None,
        authors: Sequence[str] | None = None,
        identifiers: Mapping[str, str] | None = None,
        timeout: float = 30,
        get_best_cover: bool = False,
    ) -> None:
        """
        Queue (self, cover_bytes) candidates for the supplied metadata hints.

        get_best_cover requests the source's preferred candidate. Observe abort and
        timeout as for identify; do not queue paths, streams or a completion sentinel.


        :param log: Borrowed host logger for diagnostics and progress.
        :param result_queue: Borrowed sink for ``(self, cover_bytes)`` candidates; send
            no completion sentinel.
        :param abort: Borrowed cooperative cancellation flag to check between work
            units.
        :param title: Title hint, or ``None`` when no title is supplied.
        :param authors: Author-name hints, or ``None`` when no authors are supplied.
        :param identifiers: Identifier type/value hints; optional ``None`` means no
            hints.
        :param timeout: Requested operation timeout in seconds; the SDK enforces no
            deadline.
        :param get_best_cover: Whether to prefer the source's best cover candidate.
        :return: ``None``.
        """
        ...

    def get_book_url(
        self, identifiers: Mapping[str, str]
    ) -> tuple[str, str, str] | None:
        """
        Return (identifier_type, identifier_value, url) for identifiers, or None.

        This translates known identifiers; it need not perform a network request.


        :param identifiers: Known identifier types mapped to their values.
        :return: (identifier_type, identifier_value, url) for identifiers, or None.
        """
        ...

    def get_book_url_name(self, idtype: str, idval: str, url: str) -> str:
        """
        Return a display label for the supplied identifier type/value and URL.

        The host owns escaping/rendering and must not treat the label as trusted HTML.


        :param idtype: Identifier type associated with the book URL.
        :param idval: Identifier value associated with the book URL.
        :param url: URL to describe or recognize; recognition does not authorize
            fetching.
        :return: A display label for the supplied identifier type/value and URL.
        """
        ...

    def get_book_urls(
        self, identifiers: Mapping[str, str]
    ) -> Sequence[tuple[str, str, str]]:
        """
        Return candidate (identifier_type, identifier_value, url) triples.

        An empty sequence means no known URL; it is not proof that the book is absent.


        :param identifiers: Known identifier types mapped to their values.
        :return: Candidate (identifier_type, identifier_value, url) triples.
        """
        ...

    def get_cached_cover_url(self, identifiers: Mapping[str, str]) -> str | None:
        """
        Return a remembered cover URL for identifiers, or None.

        A cached URL may be stale; this hook is not a freshness or reachability probe.


        :param identifiers: Known identifier types mapped to their values.
        :return: A remembered cover URL for identifiers, or None.
        """
        ...

    def id_from_url(self, url: str) -> tuple[str, str] | None:
        """
        Recognize url and return (identifier_type, identifier_value), or None.

        Parsing an identifier must not itself authorize fetching that URL.


        :param url: URL to describe or recognize; recognition does not authorize
            fetching.
        :return: Identifier type/value pair, or ``None`` for an unrecognized URL.
        """
        ...

    def identify_results_keygen(
        self,
        title: str | None = None,
        authors: Sequence[str] | None = None,
        identifiers: Mapping[str, str] | None = None,
    ) -> Callable[[MetadataT], SortKeyT]:
        """
        Return a ranking-key function specialized to the query hints.

        The function accepts MetadataT and returns SortKeyT. The host must choose
        a comparable key type and define ordering; the SDK supplies no ranker.


        :param title: Title hint, or ``None`` when no title is supplied.
        :param authors: Author-name hints, or ``None`` when no authors are supplied.
        :param identifiers: Identifier type/value hints; optional ``None`` means no
            hints.
        :return: A ranking-key function specialized to the query hints.
        """
        ...
