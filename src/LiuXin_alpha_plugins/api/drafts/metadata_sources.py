# Contracts adapted from calibre ebooks/metadata/sources/base.py via LiuXin-alpha.
# Copyright Kovid Goyal and calibre contributors. GPL-3.0-only.

"""Draft web metadata provider hooks, without networking, caches or browser creation."""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Protocol, Self


class Cancellation(Protocol):
    def is_set(self) -> bool: ...


class ResultQueue[ResultT](Protocol):
    """Compatible with queue.Queue; producers must observe cancellation between puts."""

    def put(
        self, item: ResultT, block: bool = True, timeout: float | None = None
    ) -> None: ...


class SourceLog(Protocol):
    def debug(self, msg: object, *args: object) -> None: ...
    def info(self, msg: object, *args: object) -> None: ...
    def warning(self, msg: object, *args: object) -> None: ...
    def error(self, msg: object, *args: object) -> None: ...
    def exception(self, msg: object, *args: object) -> None: ...


@dataclass(frozen=True, slots=True)
class SourceOption:
    """Passive option description; validation and persistence belong to the host."""

    name: str
    type: str
    default: object
    label: str
    desc: str
    choices: Mapping[str, str] | None = None


class MetadataSource[MetadataT, SortKeyT](Protocol):
    """Author entry points of Source, with safe None defaults for identifiers.

    identify queues metadata objects. download_cover queues (source, bytes), as
    the current host expects. No sentinel is queued; callback return means done.
    Queues, cancellation and logging are borrowed for the call. timeout is a
    per-call request, not an SDK-enforced deadline. Network failures propagate or
    are logged according to the owning host's policy.
    """

    @property
    def capabilities(self) -> frozenset[str]: ...
    @property
    def touched_fields(self) -> frozenset[str]: ...
    def identify(
        self,
        log: SourceLog,
        result_queue: ResultQueue[MetadataT],
        abort: Cancellation,
        title: str | None = None,
        authors: Sequence[str] | None = None,
        identifiers: Mapping[str, str] | None = None,
        timeout: float = 30,
    ) -> None: ...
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
    ) -> None: ...
    def get_book_url(
        self, identifiers: Mapping[str, str]
    ) -> tuple[str, str, str] | None: ...
    def get_book_url_name(self, idtype: str, idval: str, url: str) -> str: ...
    def get_book_urls(
        self, identifiers: Mapping[str, str]
    ) -> Sequence[tuple[str, str, str]]: ...
    def get_cached_cover_url(self, identifiers: Mapping[str, str]) -> str | None: ...
    def id_from_url(self, url: str) -> tuple[str, str] | None: ...
    def identify_results_keygen(
        self,
        title: str | None = None,
        authors: Sequence[str] | None = None,
        identifiers: Mapping[str, str] | None = None,
    ) -> Callable[[MetadataT], SortKeyT]: ...
